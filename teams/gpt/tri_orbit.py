from tri_fit import *
from scipy.optimize import minimize
def groups(tic):
    P=periods(tic);shape=np.loadtxt('tri_shape'+tic+'.csv',delimiter=',')
    sec,b,t,y,e=np.loadtxt('tri_times'+tic+'.csv',delimiter=',').T
    # origin and slope in seconds per 1000 d
    lin=np.array([np.polyfit((t[b==i]-2000)/1000,y[b==i],1,w=1/e[b==i])[::-1] for i in [0,1]])
    return P,shape,sec,b,t,y,e,lin
def series(tic,src):
    if src=='G':
        file=Path('cache/noorbit/tri')/(cat[tic]['gaia_dr4']+'.csv')
        with file.open() as f:
            a=np.array([[float(r[k]) for k in ('g_obs_time','g_flux','g_flux_error')] for r in csv.DictReader(f) if r['g_obs_time'] and r['g_flux'] and r['g_flux_error'] and int(r['g_n_obs'])>=5 and float(r['g_flux_over_error'])>30])
        t,y,e=a.T;e/=np.median(y);y/=np.median(y)
        t=Time(t+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
        e=np.hypot(e,.006)
        return t,y,e
    with open('tri_asas'+tic+'.csv') as f:a=np.array([[float(r[k]) for k in ['btjd','y','err']] for r in csv.DictReader(f) if r['band']==src])
    return a.T if len(a)>10 else ([],[],[])
def wave(t,pars,P,delays):
    u=[]
    for j in [0,1]:
        m=t-delays[j]/86400
        u.extend(evaluate(m,pars,P)[2*j:2*j+2])
    return np.array(u)
def local(tic,src,lin=None):
    P,pars,_,_,_,_,_,base=groups(tic)
    t,y,e=series(tic,src)
    if len(t)<10:return None
    d=(base if lin is None else lin)@np.array([np.ones(len(t)),(t-2000)/1000])
    def flux(u):return wave(t,pars,P,u)
    v=flux(d)
    X=np.c_[mod(t,P),v.T]
    # regularize per-dip depths to prevent over-fitting a single Gaia point
    def fun(z):return np.r_[(X@z-y)/e,z[1:9]/.008,(z[9:]-1)/.23]
    z=least_squares(fun,np.r_[1,np.zeros(8),np.ones(4)],loss='soft_l1',f_scale=2.5).x
    r=y-X@z
    e=np.hypot(e,max(.001,mad(r)**2-np.median(e)**2)**.5) if False else np.hypot(e,np.sqrt(max(0,mad(r)**2-np.median(e)**2)))
    grad=((flux(d+10)-flux(d-10))/20*z[9:,None]).reshape(2,2,-1).sum(axis=1)
    select=[]
    for j in [0,1]:
        # slope information from one pair only, omit joint wings
        keep=(abs(grad[j])>e/4500)&(abs(grad[1-j])<abs(grad[j])*.15)
        for i in np.flatnonzero(keep):
            select.append([j,t[i],d[j,i]+r[i]/grad[j,i],e[i]/abs(grad[j,i])])
    print(src,len(t),'depth factors',np.round(z[9:],2),'used',len(select),'rms',round(mad(r),4))
    return np.array(select)
def combine(tic,use):
    P,pars,sec,b,t,y,e,base=groups(tic)
    a=np.c_[b,t,y,e,np.zeros(len(y))]
    for n,src in enumerate(use):
        z=local(tic,src)
        if z is None or not len(z):continue
        a=np.r_[a,np.c_[z,np.full(len(z),n+1)]]
    return a
def geo(t,F,e,M):
    A=F*(t-2000)*2*np.pi+M
    E=A+.85*e*np.sign(np.sin(A))
    for _ in range(7):E-=(E-e*np.sin(E)-A)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sin(E)*np.sqrt(1-e*e)
class Search:
    def __init__(self,a):
        self.a=a;self.parts=[]
        for j in [0,1]:
            b,t,y,err,group=a[a[:,0]==j].T
            X=np.c_[np.ones(len(t)),(t-2000)/1000]
            Q=np.linalg.qr(X/err[:,None])[0]
            res=y/err-Q@(Q.T@(y/err))
            self.parts.append((t,y,err,Q,res))
        self.base=sum(z@z for *_,z in self.parts)
    def score(self,params,sim=None):
        F,e,M=params.T[:,:,None]
        acc=0
        for j,(t,y,err,Q,res) in enumerate(self.parts):
            x,u=geo(t,F,e,M)
            A=np.stack([x,u],axis=1)/err
            A-=(A@Q)@Q.T
            a=A[:,0];b=A[:,1]
            a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-14)
            b-=a*np.sum(a*b,axis=1,keepdims=True)
            b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-14)
            z=res if sim is None else sim[j]
            acc=acc+(a@z)**2+(b@z)**2
        return acc
    def get(self,param):
        b,t,y,err,g=self.a.T
        coeff=[];res=[];corr=[]
        for j,(t,y,err,Q,r) in enumerate(self.parts):
            x,z=geo(t,*param)
            X=np.c_[np.ones(len(t)),(t-2000)/1000,x,z]
            q=np.linalg.lstsq(X/err[:,None],y/err,rcond=None)[0]
            coeff.append(q);res.append((y-X@q)/err)
            xx,zz=geo(np.linspace(2000,2000+1/param[0],500),*param)
            corr.append(q[2]*xx+q[3]*zz)
        return np.array(coeff),np.concatenate(res),np.corrcoef(corr)[0,1]
    def run(self,N=300):
        rng=np.random.default_rng(400)
        sim=[];norm=0
        for t,y,err,Q,res in self.parts:
            u=np.array([rng.permutation(res) for _ in range(N)]).T
            u-=Q@(Q.T@u)
            sim.append(u);norm+=np.sum(u*u,axis=0)
        fs=np.linspace(1/6000,1/100,601)
        grid=np.array([[f,e,m] for f in fs for e in [0,.25,.5,.7,.85] for m in (np.arange(16)*np.pi/8 if e else [0])])
        peak=np.zeros(N);gain=[]
        for k in range(0,len(grid),256):
            sub=grid[k:k+256]
            gain.extend(self.score(sub))
            peak=np.maximum(peak,self.score(sub,sim).max(axis=0))
        gain=np.array(gain)
        print('grid',len(grid),'null >= observed',sum(peak/norm>=max(gain)/self.base),'/',N,'frac',round(max(gain)/self.base,5),'null q99',round(np.percentile(peak/norm,99),5))
        top=grid[gain.reshape(len(fs),-1).argmax(axis=1)+np.arange(len(fs))*65]
        delta=self.base-gain.reshape(len(fs),-1).max(axis=1)
        minima=np.r_[0,find_peaks(-delta)[0],len(fs)-1]
        cand=[]
        for i in minima[np.argsort(delta[minima])[:60]]:
            def chi(q):return self.base-self.score(np.array([[q[0]/1000,*q[1:]]]))[0]
            z=minimize(chi,top[i]*[1000,1,1],bounds=[(1/6,10),(0,.9),(None,None)],method='Nelder-Mead',options={'maxiter':600,'xatol':1e-7})
            par=z.x/[1000,1,1]
            coeff,r,rho=self.get(par)
            cand.append([1/par[0],*par[1:],r@r,rho,*coeff.ravel()])
        return np.array(sorted(cand,key=lambda q:q[3]))
def run(tic,use):
    a=combine(tic,use)
    job=Search(a)
    results=job.run()
    out='tri_'+tic+'_'+(use or 'T')
    np.savetxt(out+'_data.csv',a,delimiter=',',header='pair,t,seconds,error,group')
    np.savetxt(out+'_modes.csv',results,delimiter=',',header='period,e,phase,chi2,rho,a0,a1,ax,ay,b0,b1,bx,by')
    print('base',job.base,'obs',len(a),'dof',len(a)-11)
    print(np.round(results[:8,:5],3))
if __name__=='__main__':run(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else '')
