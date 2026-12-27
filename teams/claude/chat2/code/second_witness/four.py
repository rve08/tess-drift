"""TIC 263306118: one third star / + own lap changing / + a fourth body. Clock = Gaia + TESS + ASAS-3 (+ speeds)"""
import sys;sys.path.insert(0,'/home/claude/rv/w2')
from bend import *
TIC='263306118'
def data():
    """errors as measured: the 848 s of extra scatter from the first list is taken out again (it stood for the bend)"""
    U=json.load(open(W2+'allclocks.json'))[TIC];S_=[[np.array(x,float) for x in s] for s in U['sets']];se=json.load(open(W2+'orbits.json'))[TIC]['se'];S_[0][2]=np.sqrt(np.maximum(S_[0][2]**2-se**2,20.**2));return S_
def fitall(D_,rv,Pin,kind,p0,p4=None,sc=1.,sr=1.4,se=0.,own=False):
    """kind: a | b | c. D_: t,y,e,flag. linear parts solved. p=lnP,e,w,M0 ; c adds lnP4,phi (round orbit) and links the clock and speed of body 4"""
    t,y,e,fl=D_;tv,v,ev=rv;w=1/np.hypot(e*sc,se);wv=1/np.hypot(ev,sr);Bv=rvbase(tv,Pin,False);x=(t-2600)/1000;xv=(tv-2600)/1000
    base_=[np.ones(len(t)),x]+([fl] if fl.any() else []);nb=len(base_)
    def rows(p):
        U=Vs(t,*[np.array([q]) for q in(np.exp(p[0]),p[1],p[2],p[3])])[0];C=[*base_,U];Z=[np.zeros(len(tv))]*nb+[np.zeros(len(tv))]
        # speed of the third star's wave has its own size
        C2=[np.zeros(len(t))]*(Bv.shape[1]+1);Z2=[*Bv.T,Vr(tv,np.exp(p[0]),*p[1:4])]
        if kind=='b': C.append(x*x);Z.append(0*tv)          # own lap: no change of speed
        if kind=='B': C.append(x*x);Z.append(299792.458*2*xv/86.4e6)   # same bend, but from the light path
        if kind in('c','c3'):
            P4=np.exp(p[4]);om=tau/P4;a=om*(t-2600);av=om*(tv-2600);k=299792.458*om/86400
            C+= [np.sin(a),np.cos(a)];Z+=[k*np.cos(av),-k*np.sin(av)]
        return np.vstack([np.stack(C+C2,1)*w[:,None],np.stack(Z+Z2,1)*wv[:,None]])
    z=np.r_[y*w,v*wv]
    def lin(p): X=rows(p);c=np.linalg.lstsq(X,z,rcond=1e-10)[0];return z-X@c,c,X
    best=None;starts=[[*q,*(p4 or [])] for q in p0]
    lo=[np.log(150),0,-30,-30]+([np.log(2500)] if kind=='c' else []);hi=[np.log(60000),.93,30,30]+([np.log(60000)] if kind=='c' else [])
    for s in starts:
        s=np.array(s);s[1]=np.clip(s[1],.01,.9)
        try: r=least_squares(lambda p:lin(p)[0],s,bounds=(lo,hi),x_scale=[.02,.1,.3,.3]+([.1] if kind=='c' else []))
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    r,c,X=lin(best.x);nt=len(t);return dict(p=best.x.tolist(),chi=float(r@r),chi_clock=float(r[:nt]@r[:nt]),chi_speed=float(r[nt:]@r[nt:]),c=c.tolist(),nb=nb,k=X.shape[1]+len(best.x),r=r.tolist(),cov=np.linalg.pinv(X.T@X))
