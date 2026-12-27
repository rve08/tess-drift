"""TIC 32000625. Simultaneous light time and third-star velocities.
Run from teams/gpt. Threads for BLAS should be set to 1.
"""
from r5_external import Fit,combined,rvdata,diag,kepler,base,read,save,np,TAU
from scipy.optimize import least_squares, minimize_scalar
from scipy.linalg import block_diag
from scipy.stats import chi2
tic='32000625'
c=299792.458
tess=Fit(tic,combined(tic))
tr,rv,sr=rvdata(tic)
nt=len(tess.t)
y=np.r_[tess.y,rv]
t=np.r_[tess.t,tr]
err=np.r_[tess.err,sr]
kind=np.r_[tess.s.astype(int),np.full(len(rv),2)]
sec=np.r_[tess.sector,np.zeros(len(rv))]
pin=float(diag[tic]['period'])
phase=TAU*(tr-float(diag[tic]['p']))/pin
X=block_diag(tess.X,np.ones((len(tr),1)))
start=np.array([750.,.49,1956.,.15,410.,16.])
lower=np.array([600.,.001,1580.,-np.pi,10.,.01])
upper=np.array([940.,.95,2310.,np.pi,4000.,200.])
def sampling(order=0):
    # Discrete Gaussian quadrature with the actual retained timing weights
    tt=tess.ts*tess.span+tess.epoch
    idx=np.r_[tess.start,len(tt)]
    if not order:return tt,tess.weights,idx[:-1]
    T=[];W=[];I=[]
    for a,b in zip(idx,idx[1:]):
        x,w=tt[a:b],tess.weights[a:b]
        I.append(len(T))
        if len(x)>order:
            Q=np.linalg.qr(np.vander((x-x.mean())/10,order,increasing=True)*np.sqrt(w)[:,None])[0]
            x,V=np.linalg.eigh(Q.T@(x[:,None]*Q))
            w=V[0]**2
        T.extend(x);W.extend(w)
    return np.array(T),np.array(W),np.array(I)
full=sampling();fast=sampling(4)
def design(q,sample=fast):
    P,e,T,w,A,K=q
    tt,weight,ix=sample
    times=np.concatenate([tt,tr])
    M=TAU*(times-T)/P
    E=kepler(M,e);C=np.cos(E);S=np.sin(E)
    D=1-e*C;B=np.sqrt(1-e*e)
    U,V=np.sin(w),np.cos(w)
    dE=np.array([-M/P,S,np.full_like(C,-TAU/P)])/D
    W=(C-e)*U+B*S*V
    Z=(C-e)*V-B*S*U
    dt=dE*(-S*U+B*C*V)
    dt[1]+=-U-e/B*S*V
    # RV of C = -K * [cos(nu + omega_AB) + e cos(omega_AB)].
    F=Z/D+e*V
    df=dE*((-S*V-B*C*U)*D-Z*e*S)/D**2
    df[1]+=(-V+e/B*S*U)/D+Z*C/D**2+V
    n=len(tt)
    def avg(a):return np.add.reduceat(a[..., :n]*weight,ix,axis=-1)
    out=np.r_[A*avg(W),-K*F[n:]]
    J=np.zeros((len(y),6))
    J[:nt,:3]=A*avg(dt).T
    J[:nt,3]=A*avg(Z);J[:nt,4]=avg(W)
    J[nt:,:3]=-K*df[:,n:].T
    J[nt:,3]=K*(W[n:]/D[n:]+e*U);J[nt:,5]=-F[n:]
    return out,J
def derived(q):
    p,e,tp,w,a,k=q
    ka=TAU*c*a/(p*86400*np.sqrt(1-e*e))
    fm=(a/499.004784)**3/(p/365.2568983)**2
    r=k/ka
    mc=fm*(1+r)**2
    return dict(P=p,e=e,Tperi=tp,omega=np.degrees(w),A=a,semi_delay=a*np.sqrt(1-e*e*np.cos(w)**2),
                K_AB=ka,K_C=k,axis_AB=a/499.004784,ratio=r,f=fm,M_C_proj=mc,M_AB_proj=mc*r)
def noise(jitter):return np.hypot(err,np.asarray(jitter)[kind])
class Problem:
    def __init__(self,mode='joint',jitter=(15,18,2),mask=None,inner=False,sample=fast,sig=None,extra=None):
        self.mode=mode;self.sample=sample
        self.sig=noise(jitter) if sig is None else sig
        self.sel=np.ones(len(y),bool) if mask is None else mask.copy()
        p=np.arange(6)
        H=X
        if inner:H=np.column_stack([H,np.r_[np.zeros(nt),np.sin(phase)],np.r_[np.zeros(nt),np.cos(phase)]])
        if extra is not None:H=np.column_stack([H,extra])
        if mode=='time':self.sel&=kind<2;p=p[:5]
        if mode=='rv':self.sel&=kind==2;p=p[p!=4]
        self.p=p
        self.H=H[:,np.any(H[self.sel]!=0,axis=0)]
        self.W=(1/self.sig[self.sel])[:,None]
        self.B=self.H[self.sel]*self.W
        self.inv=np.linalg.pinv(self.B)
        self.dof=sum(self.sel)-len(self.p)-np.linalg.matrix_rank(self.B)
    def fit(self,obs=y,q0=start):
        pos=self.p;idx=self.sel
        def call(z):
            q=q0.copy();q[pos]=z
            pred,J=design(q,self.sample)
            R=np.column_stack([pred[idx]-obs[idx],J[idx][:,pos]])*self.W
            return R-self.B@(self.inv@R)
        key=None;result=None
        def eval_at(z,deriv):
            nonlocal key,result
            if key is None or not np.array_equal(key,z):
                key=z.copy();result=call(z)
            return result[:,1:] if deriv else result[:,0]
        opt=least_squares(lambda z:eval_at(z,False),q0[pos],jac=lambda z:eval_at(z,True),bounds=(lower[pos],upper[pos]),
             x_scale=np.array([10,.1,40,.3,60,3])[pos],ftol=1e-10,xtol=1e-10,gtol=1e-9,max_nfev=300)
        if not opt.success:raise RuntimeError(opt.message)
        q=q0.copy();q[pos]=opt.x
        pred=design(q,self.sample)[0]
        co=self.inv@((obs[idx]-pred[idx])*self.W[:,0])
        pred+=self.H@co
        return dict(q=q,chi=2*opt.cost,dof=self.dof,co=co,pred=pred,res=obs-pred)
def triple(jit,obs=y,mask=None,inner=False,sample=fast,sig=None):
    a=[]
    for name in ['joint','time','rv']:
        p=Problem(name,jit,mask,inner,sample,sig)
        out=p.fit(obs)
        a.append(out)
    return a
def jitfit():
    # Conditional likelihood for extra dispersion, per data type.
    jit=[15,18,2]
    for _ in range(12):
        out=Problem(jitter=jit).fit()
        prev=jit.copy()
        for k in range(3):
            use=kind==k
            def objective(s):
                var=err[use]**2+s*s
                return np.sum(np.log(var)+out['res'][use]**2/var)
            jit[k]=minimize_scalar(objective,bounds=(0,70 if k<2 else 12),method='bounded').x
        if np.max(np.abs(np.subtract(prev,jit)))<1e-5:break
    return jit
def write(jit):
    a=triple(jit,sample=full)
    rr=[]
    for name,out in zip(['joint','time','rv'],a):
        d=derived(out['q'])
        if name=='time':
            for key in ['K_C','ratio','M_C_proj','M_AB_proj']:d[key]=None
        if name=='rv':
            for key in ['A','semi_delay','K_AB','axis_AB','ratio','f','M_C_proj','M_AB_proj']:d[key]=None
        rr.append(dict(fit=name,**d,chi=out['chi'],dof=out['dof']))
        print(name,np.round(out['q'],5),out['chi'],out['dof'],out['co'])
    print('delta',a[0]['chi']-a[1]['chi']-a[2]['chi'])
    return rr,a
if __name__=='__main__':
    jit=jitfit()
    print('fitted jitters',jit)
    for j in [jit,[15,18,2],[0,0,0]]:
        rr,a=write(j)
        print(derived(a[0]['q']))
    from scipy.optimize._numdiff import approx_derivative
    print('derivative discrepancy',np.max(abs(approx_derivative(lambda q:design(q)[0],start)-design(start)[1])))
