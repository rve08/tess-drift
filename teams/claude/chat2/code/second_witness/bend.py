"""is the bend of a clock a far body (speed trend) or the pair's own lap? speeds and clock in one fit, orbit shared"""
import sys;sys.path.insert(0,'/home/claude/rv/w2')
from wit import *
from scipy.optimize import least_squares
def gspeed(s):
    if s['role']=='check':
        z=np.load(sl.G+f"cache/slide/{s['gaia']}.npz");b=z['b']
        return b[:3]
    b=[[g(r[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for r in rd(s['gaia'],KI[2]) if r['rv_validity_flag']=='true'];return np.array(sorted(x for x in b if np.all(np.isfinite(x)) and x[2]>0)).T
def Vr(t,P,e,w,M):
    M_=tau*(t-2600)/P+M;E=M_+e*np.sin(M_)
    for _ in range(20): E-=(E-e*np.sin(E)-M_)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return np.cos(nu+w)+e*np.cos(w)
def rvbase(t,Pin,trend=True):
    z=tau*(t-2600)/Pin;c=[np.ones(len(t)),(t-2600)/1000] if trend else [np.ones(len(t))]
    c+=[np.sin(z),np.cos(z)]
    if len(t)>=16: c+=[np.sin(2*z),np.cos(2*z)]
    return np.stack(c,1)
def solve(sets,rv,Pin,p0,quad=True,trend=True,sr=None,sc=None):
    """p=lnP,e,w,M0; linear: clock base+A, speed base+K. returns everything"""
    t,y,e,fl=[np.concatenate(x) for x in zip(*sets)];B=base(t,quad,fl);tv,v,ev=rv;Bv=rvbase(tv,Pin,trend);sr=1. if sr is None else sr;sc=1. if sc is None else sc
    def lin(p,sr,sc):
        P=np.exp(p[0]);U=Vs(t,*[np.array([x]) for x in(P,p[1],p[2],p[3])])[0];w=1/(e*sc);X=np.c_[B,U]*w[:,None];c=np.linalg.lstsq(X,y*w,rcond=None)[0];r1=y*w-X@c
        wv=1/np.hypot(ev,sr);Y=np.c_[Bv,Vr(tv,P,*p[1:])]*wv[:,None];d=np.linalg.lstsq(Y,v*wv,rcond=None)[0];r2=v*wv-Y@d;return c,d,r1,r2,X,Y
    p=np.array(p0,float)
    for it in range(4):
        f=lambda p:np.concatenate(lin(p,sr,sc)[2:4]);best=None
        for q in ([p] if it else [p,p+[.05,0,0,0],p-[.05,0,0,0],p+[0,.1,0,0],p-[0,.1,0,0]]):
            q=np.array(q);q[1]=np.clip(q[1],.01,.9)
            r=least_squares(f,q,bounds=([np.log(150),0,-30,-30],[np.log(60000),.95,30,30]),x_scale=[.02,.1,.3,.3]);best=r if best is None or r.cost<best.cost else best
        p=best.x;c,d,r1,r2,X,Y=lin(p,sr,sc);nv=len(tv)-Y.shape[1];md=np.median(ev);rob=np.sum(r2**2)/nv
        # extra scatter so that chi2 per point is 1
        lo,hi=0.,200.
        for _ in range(40):
            m=(lo+hi)/2;wv=1/np.hypot(ev,m);res=(r2*np.hypot(ev,sr));
            if np.sum((res*wv)**2)>nv: lo=m
            else: hi=m
        sr=max(.05,m)
    Cv=np.linalg.pinv(Y.T@Y);return dict(p=p.tolist(),clock=c.tolist(),speed=d.tolist(),chi_c=float(r1@r1),nc=len(t),kc=X.shape[1],sr=float(sr),nv=len(tv),trend=float(d[1]) if trend else 0.,strend=float(np.sqrt(Cv[1,1])) if trend else 0.,K=float(d[-1]),A=float(c[-1]),c2=float(c[2]) if quad else 0.,sc2=float(np.sqrt(np.linalg.pinv(X.T@X)[2,2])) if quad else 0.,r2=r2,lin=lin,sc=sc)
def fake(sets,rv,Pin,o,n=1000,seed=4):
    """leftovers shuffled; orbit held inside its own small errors is ignored: only the speed base is refit (orbit comes from the clock)"""
    tv,v,ev=rv;rng=np.random.default_rng(seed);p=np.array(o['p']);Bv=rvbase(tv,Pin);wv=1/np.hypot(ev,o['sr']);Y=np.c_[Bv,Vr(tv,np.exp(p[0]),*p[1:])]*wv[:,None];M_=np.linalg.pinv(Y);f=len(tv)/(len(tv)-Y.shape[1]);r=o['r2'];return float(np.std([ (M_@(r[rng.integers(0,len(r),len(r))]*np.sqrt(f)))[1] for _ in range(n)]))
def clocksets(t,U,old=None):
    """saved clocks; Gaia and TESS points moved by whole half laps onto the dense ASAS-SN curve where there is one"""
    o=U[t];S_=[[np.array(x,float) for x in s] for s in o['sets']];nm=o['names'];half=43200*(R_[t]['P'] if False else SB[t]['P']);moved=0
    if 'ASAS-SN' in nm:
        Y=S_[nm.index('ASAS-SN')];x=(Y[0]-2600)/1000;M_=S_[0]
        for it in range(3):
            k=np.interp(M_[0],Y[0],Y[1]);d=M_[1]-k;j=(M_[0]>Y[0].min()-150)&(M_[0]<Y[0].max()+150);z=np.angle(np.mean(np.exp(1j*tau*d[j]/half)))*half/tau;n=np.round((d-z)/half);n[~j]=0
            if np.all(n==0): break
            M_[1]-=n*half;moved+=int(np.abs(n).sum())
        z=np.round(np.median(M_[1]-np.interp(M_[0],Y[0],Y[1]))/half);M_[1]-=z*half
    keep=[s for s,n in zip(S_,nm) if n!='ASAS-3' or old];return [tuple(s) for s in keep],[n for n in nm if n!='ASAS-3' or old],moved
def bendtest(t):
    try:
        U=json.load(open(W2+'allclocks.json'));R=json.load(open(W2+'orbits.json'));r=R[t];q=orbit(r);old=not('ASAS-SN' in U[t]['names']);sets,nm,mv=clocksets(t,U,old)
        s=SB[t];rv=gspeed(s);F=full(sets,q,r.get('A') or -r['K']*q[0]*86400/tau/299792.458,True,True);sc=max(1.,np.sqrt(F['chi2']/(F['n']-F['k'])))
        o=solve(sets,rv,s['P'],[np.log(F['P']),np.clip(F['e'],.01,.9),F['w'],F['M0']],sc=sc);o0=solve(sets,rv,s['P'],o['p'],trend=False,sc=sc);bs=fake(sets,rv,s['P'],o)
        return t,dict(names=nm,moved=mv,lap=float(np.exp(o['p'][0])),e=o['p'][1],K=o['K'],A=o['A'],c2=o['c2'],sc2=o['sc2'],trend=o['trend'],strend=o['strend'],boot=bs,expect=.0069399*o['c2'],sexpect=.0069399*o['sc2'],sr=o['sr'],nv=o['nv'],nc=o['nc'],sc=float(sc),clock_only=dict(P=F['P'],e=F['e'],c2=F['c2'],sc2=F['sc2'],A=F['A'],chi2=F['chi2']),size=float(o['A']/(-o['K']*np.exp(o['p'][0])*86400/tau/299792.458*np.sqrt(1-o['p'][1]**2))))
    except Exception:
        import traceback;return t,dict(fail=traceback.format_exc()[-700:])
