from laps_light import *
from scipy.stats import chi2,norm
from astropy.time import Time
D=86400
tau=2*np.pi
def get(tic,pair,mode='main',which='ps',omit=(),independent=False):
    a=[r for r in read('laps_'+mode+'.csv') if r['tic']==tic and r['pair']==pair and r['status']=='ok' and r['kind'] in which and int(r['sector']) not in omit]
    return Clock(tic,pair,a,independent)
class Clock:
    def __init__(self,tic,pair,rows,independent):
        self.tic=tic;self.pair=pair
        self.period=float(stars[tic]['pair_'+pair+'_d'])
        self.t,self.err,self.n,self.s,self.sector=np.array([[float(r[k]) for k in ('mid','err','cycle')]+[r['kind']=='s',int(r['sector'])] for r in rows]).T
        self.X=np.c_[1-self.s,self.s,self.n]
        if independent:self.X=np.c_[self.X,self.n*self.s]
        self.y=(self.t-self.n*self.period-self.t.mean())*D
        self.setnoise()
    def setnoise(self,floor=30,extra=0,cluster=0):
        self.e=np.sqrt(self.err**2+floor**2+extra**2)
        C=np.diag(self.e**2)+cluster**2*(self.sector[:,None]==self.sector)
        self.W=np.linalg.inv(np.linalg.cholesky(C))
        X=self.W@self.X
        self.L=(np.eye(len(X))-X@np.linalg.pinv(X))@self.W
        self.z=self.L@self.y
        self.null=self.z@self.z
        self.rank=np.linalg.matrix_rank(X)
        self.coef=np.linalg.pinv(X)@self.W@self.y
        self.res=self.y-self.X@self.coef
    def model(self,G,M,cutoff=True):
        # batched variable projection with positive coefficient for M
        g=G@self.L.T
        m=M@self.L.T
        gg=np.sum(g*g,axis=-1).clip(1.e-30)
        gm=np.sum(g*m,axis=-1)/gg
        m=m-gm[...,None]*g
        mm=np.sum(m*m,axis=-1).clip(1.e-30)
        y=self.z
        amp=(g@y)/gg
        d=np.maximum(0,(m@y)/mm)*cutoff
        gain=amp**2*gg+d**2*mm
        return gain,amp-d*gm,d
def forward(t,p,e,tp,w):
    l=(t-tp[...,None])*tau/p[...,None]
    e=e[...,None];w=w[...,None]
    E=l+e*.85*np.sign(np.sin(l))
    for _ in range(7):E-=(E-e*np.sin(E)-l)/(1-e*np.cos(E))
    x=np.cos(E);y=np.sin(E)
    G=x*np.sin(w)+np.sqrt(1-e*e)*y*np.cos(w)
    v=np.arctan2(np.sqrt(1-e*e)*y,x-e)
    return G,(v-l+np.pi)%tau-np.pi+e*np.sin(v)
def orbit(tic):
    r=stars[tic]
    p,e,tp,w,dp,dt=[float(r[k]) for k in ('P_out_d','e','t_peri_btjd_tcb','omega_deg','P_out_err','t_peri_err')]
    tp=Time(tp+2457000,format='jd',scale='tcb').tdb.jd-2457000
    return p,e,tp,np.radians(w),dp,dt
def ensemble(tic,N=600,ng=9):
    p,e,tp,w,dp,dt=orbit(tic)
    rng=np.random.default_rng(int(tic))
    ps=np.r_[p,np.exp(rng.uniform(np.log(100),np.log(1500),N))]
    es=np.r_[e,rng.uniform(0,.9,N)]
    ts=np.r_[tp,tp+ps[1:]*rng.random(N)]
    ws=np.r_[w,rng.uniform(0,tau,N)]
    step=np.linspace(-2,2,ng) if ng>1 else np.zeros(1)
    u,v=np.meshgrid(step,step)
    return tuple(np.broadcast_to(a,(N+1,ng*ng)).ravel() for a in [ps[:,None]*(1+dp/p*u.ravel()),es[:,None],ts[:,None]+ps[:,None]*dt/p*v.ravel(),ws[:,None]])
def test(clocks,N=600,ng=9):
    pars0=ensemble(clocks[0].tic,N,ng)
    fits=[]
    for a in clocks:
        g,m=forward(a.t,*pars0)
        q=a.model(g,m,a.period**2*D/(tau*pars0[0])>=30)
        fits.append(q)
    score=sum(fit[0] for fit in fits).reshape(N+1,-1)
    best=score.max(axis=1)
    ix=score[0].argmax()
    result=[]
    for a,(gain,amp,d) in zip(clocks,fits):
        vals=gain.reshape(N+1,-1).max(axis=1)
        p,e,tp,w=[v[ix] for v in pars0]
        g,m=forward(a.t,*[v[ix] for v in pars0])
        use=a.period**2*D/(tau*p)>=30
        Z=np.column_stack([a.X,g]+([m] if use else []))
        inv=np.linalg.pinv(a.W@Z)
        cov=inv@inv.T
        chi=max(0,a.null-gain[ix])
        dof=len(a.t)-np.linalg.matrix_rank(Z)
        scale=np.sqrt(max(1,chi/max(1,dof)))
        sigmas=np.sqrt(np.diag(cov))*scale
        residual=a.L@(a.y-amp[ix]*g-d[ix]*m)
        result.append(dict(tic=a.tic,pair=a.pair,n=len(a.t),p=p,tp=tp,null=a.null,gain=gain[ix],chi=chi,dof=dof,amp=amp[ix],amp_err=sigmas[a.X.shape[1]],d=d[ix],d_err=sigmas[-1] if use else 0,Gpp=np.ptp(g)*abs(amp[ix]),Mpp=np.ptp(m)*d[ix],maxres=max(abs(residual)),wrong=int(sum(vals[1:]>=vals[0])),joint_wrong=int(sum(best[1:]>=best[0])),N=N))
    return result
def report(r):
    for v in r:print(v['tic'],v['pair'],*[round(float(v[k]),2) for k in ('p','tp','null','gain','chi','dof','amp','amp_err','d','d_err','wrong','joint_wrong')])
if __name__=='__main__':
    for tic in ids:
        clocks=[get(tic,j) for j in 'AB']
        for a in clocks:
            print(tic,a.pair,len(a.t),'period',a.period+a.coef[-1]/D,'approx phase',((a.coef[1]-a.coef[0])/D/a.period)%1)
            for s in np.unique(a.sector):
                for k in [0,1]:
                    j=(s==a.sector)&(a.s==k)
                    if j.any():print(int(s),'ps'[k],np.round(a.res[j]).astype(int),np.round(a.err[j]).astype(int))
        report(test(clocks,ng=1));report(test(clocks))
        report(test([get(tic,j,independent=True) for j in 'AB']))
