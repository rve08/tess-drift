import numpy as np
from scipy.optimize import minimize
from who_ltte import true_anomaly, ltte_shape

def grid_fit(t,E,sig,P,ne=8,nom=10,ntp=10,keep=3,refine=True):
    t=np.asarray(t,float); E=np.asarray(E,float); sig=np.asarray(sig,float)
    Ec=E-E.mean(); N=len(t)
    ge=np.linspace(0.0,0.8,ne)
    gom=np.linspace(0,2*np.pi,nom,endpoint=False)
    gtp=np.linspace(0,P,ntp,endpoint=False)
    Es=[]; Oms=[]; Tps=[]
    # include e=0 only once per tau (omega irrelevant), with omega=0
    for e in ge:
        oms=np.array([0.0]) if e==0 else gom
        ee,oo,tt=np.meshgrid([e],oms,gtp,indexing='ij')
        Es.append(ee.ravel()); Oms.append(oo.ravel()); Tps.append(tt.ravel())
    ee=np.concatenate(Es); oo=np.concatenate(Oms); tt=np.concatenate(Tps)
    G=len(ee)
    # compute f grid
    M=2*np.pi*((t[None,:]-tt[:,None])/P)
    M=(M+np.pi)%(2*np.pi)-np.pi
    Ecc=M.copy()
    for _ in range(20):
        Ecc=Ecc-(Ecc-ee[:,None]*np.sin(Ecc)-M)/(1-ee[:,None]*np.cos(Ecc))
    nu=2*np.arctan2(np.sqrt(1+ee[:,None])*np.sin(Ecc/2),np.sqrt(1-ee[:,None])*np.cos(Ecc/2))
    F=(1-ee[:,None]**2)/(1+ee[:,None]*np.cos(nu))*np.sin(nu+oo[:,None])
    w=1.0/sig; w2=w*w
    B=np.vstack([np.ones(N),Ec]).T
    Bw=B*w[:,None]; yw=t*w
    # precompute
    b00=np.sum(Bw[:,0]**2); b01=np.sum(Bw[:,0]*Bw[:,1]); b11=np.sum(Bw[:,1]**2)
    y0=np.sum(yw*Bw[:,0]); y1=np.sum(yw*Bw[:,1]); yty=np.sum(yw*yw)
    Fw=F*w[None,:]  # G,N
    g02=Fw@Bw[:,0]; g12=Fw@Bw[:,1]; g22=(Fw*Fw).sum(axis=1)
    gy=Fw@yw
    # solve 3x3 in batch
    a00=np.full(G,b00); a01=np.full(G,b01); a11=np.full(G,b11)
    A=np.zeros((G,3,3)); A[:,0,0]=a00; A[:,0,1]=b01; A[:,0,2]=g02; A[:,1,0]=b01; A[:,1,1]=b11; A[:,1,2]=g12
    A[:,2,0]=g02; A[:,2,1]=g12; A[:,2,2]=g22
    rhs=np.vstack([np.full(G,y0),np.full(G,y1),gy]).T
    try:
        c=np.linalg.solve(A,rhs[...,None])[...,0]
    except np.linalg.LinAlgError:
        c=np.array([np.linalg.lstsq(A[i],rhs[i],rcond=None)[0] for i in range(G)])
    chi=yty-np.sum(c*rhs,axis=1)
    order=np.argsort(chi)
    def fun(x):
        e,om,tp=x
        if not (0<=e<=0.8): return 1e99
        f=ltte_shape(t,P,e,om,tp)
        Xw=np.vstack([np.ones(N),Ec,f]).T*w[:,None]
        co,*_=np.linalg.lstsq(Xw,t*w,rcond=None)
        r=(t-np.vstack([np.ones(N),Ec,f]).T@co)*w
        return float(np.dot(r,r))
    best=(float(chi[order[0]]),ee[order[0]],oo[order[0]],tt[order[0]])
    if refine:
        for idx in order[:keep]:
            res=minimize(fun,np.array([ee[idx],oo[idx],tt[idx]]),method='Nelder-Mead',options={'maxiter':800,'xatol':1e-9,'fatol':1e-7})
            v=float(fun(res.x))
            if v<best[0]: best=(v,float(abs(res.x[0])),float(res.x[1]),float(res.x[2]))
    chi2,e,om,tp=best
    e=min(max(abs(e),0.0),0.8)
    f=ltte_shape(t,P,e,om,tp)
    X=np.vstack([np.ones(N),Ec,f]).T
    c,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)
    chi2=float(np.sum(((t-X@c)/sig)**2))
    return dict(chi2=chi2,e=e,omega=om%(2*np.pi),tp=tp%P,A=c[2]*86400,c=c,P=P,k=6,n=N)
