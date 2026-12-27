import numpy as np
from scipy.optimize import minimize

def true_anomaly(t,P,e,tp):
    M=2*np.pi*((t-tp)/P)
    # reduce M to [-pi,pi] for stability
    M=(M+np.pi)%(2*np.pi)-np.pi
    E=M.copy()
    for _ in range(25):
        E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return nu

def ltte_shape(t,P,e,om,tp):
    nu=true_anomaly(t,P,e,tp)
    return (1-e*e)/(1+e*np.cos(nu))*np.sin(nu+om)

class Fit:
    pass

def _linfit(t,Ec,sig,columns):
    X=np.vstack([np.ones_like(t),Ec]+columns).T
    Xw=X/sig[:,None]; yw=t/sig
    c,*_=np.linalg.lstsq(Xw,yw,rcond=None)
    r=(t-X@c)/sig
    return float(np.dot(r,r)),c

def fit_single(t,E,sig,P,nstart=3):
    t=np.asarray(t,float); E=np.asarray(E,float); sig=np.asarray(sig,float)
    Ec=E-E.mean(); tm=t.mean()
    # grid
    ge=np.array([0.0,0.05,0.12,0.22,0.35,0.5,0.65,0.8])
    gom=np.linspace(0,2*np.pi,10,endpoint=False)
    gtp=np.linspace(0,P,10,endpoint=False)
    records=[]
    # e=0: only phase matters (om+phase); evaluate with om=0 over phases
    for e in ge:
        oms=[0.0] if e==0 else gom
        for om in oms:
            for tp in gtp:
                f=ltte_shape(t,P,e,om,tp)
                chi,c=_linfit(t,Ec,sig,[f])
                records.append((chi,e,om,tp))
    records.sort(key=lambda x:x[0])
    best=(records[0][0],records[0][1:])
    def fun(x):
        e,om,tp=x
        e=float(e)
        if not (0.0<=e<=0.8): return 1e99
        f=ltte_shape(t,P,e,om,tp)
        chi,c=_linfit(t,Ec,sig,[f])
        return chi
    starts=[]
    for r in records[:nstart]: starts.append(r[1:])
    # one broad random-ish deterministic extra start
    starts.append((0.4,1.1,0.5*P))
    out=[]
    for s0 in starts:
        res=minimize(fun,np.array(s0),method='Nelder-Mead',options={'maxiter':1200,'xatol':1e-9,'fatol':1e-7})
        e,om,tp=res.x; e=abs(e)
        if e>0.8: e=0.8
        f=ltte_shape(t,P,e,om,tp); chi,c=_linfit(t,Ec,sig,[f])
        out.append((chi,e,float(om%(2*np.pi)),float(tp%P),c))
    chi,e,om,tp,c=min(out,key=lambda z:z[0])
    r=Fit(); r.P=P; r.chi2=chi; r.e=e; r.omega=om; r.tp=tp; r.A=c[2]*86400; r.c=c
    r.k=6; r.n=len(t); r.resid_c=c
    return r

def fit_both(t,E,sig,P1,P2,nstart=8,seed=1):
    t=np.asarray(t,float); E=np.asarray(E,float); sig=np.asarray(sig,float)
    Ec=E-E.mean(); rng=np.random.default_rng(seed)
    def calc(x):
        e1,om1,tp1,e2,om2,tp2=x
        e1=float(np.clip(abs(e1),0,0.8)); e2=float(np.clip(abs(e2),0,0.8))
        f1=ltte_shape(t,P1,e1,om1,tp1); f2=ltte_shape(t,P2,e2,om2,tp2)
        chi,c=_linfit(t,Ec,sig,[f1,f2])
        return chi,(e1,om1,tp1,e2,om2,tp2,c,f1,f2)
    starts=[]
    # seed from random grid + single-fit-like ecc values
    for _ in range(nstart):
        e1=rng.choice([0.0,0.1,0.3,0.5,0.7]); e2=rng.choice([0.0,0.1,0.3,0.5,0.7])
        starts.append((e1,rng.uniform(0,2*np.pi),rng.uniform(0,P1),e2,rng.uniform(0,2*np.pi),rng.uniform(0,P2)))
    bestchi=1e99; bestx=None
    for s0 in starts:
        res=minimize(lambda x: calc(x)[0],np.array(s0),method='Nelder-Mead',
                     options={'maxiter':5000,'xatol':1e-8,'fatol':1e-6})
        chi,aux=calc(res.x)
        if chi<bestchi: bestchi=chi; bestx=aux
    e1,om1,tp1,e2,om2,tp2,c,f1,f2=bestx
    r=Fit(); r.P1=P1; r.P2=P2; r.chi2=bestchi; r.e1=e1; r.omega1=om1%(2*np.pi); r.tp1=tp1%P1
    r.e2=e2; r.omega2=om2%(2*np.pi); r.tp2=tp2%P2; r.A1=c[2]*86400; r.A2=c[3]*86400; r.c=c
    r.k=10; r.n=len(t)
    return r

def null_fit(t,E,sig):
    t=np.asarray(t,float); E=np.asarray(E,float); sig=np.asarray(sig,float)
    Ec=E-E.mean(); chi,c=_linfit(t,Ec,sig,[])
    r=Fit(); r.chi2=chi; r.k=2; r.n=len(t); r.c=c; r.e=None
    return r
