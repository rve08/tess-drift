# blind test of the frozen orbits on Gaia's brightness (RULE_next_laps.md 5)
import sys,json,pickle;sys.path.insert(0,'code')
import nob_n as n,nob_gl as gl,nob_o as o,numpy as np
class T(gl.GL):
    def __init__(s,t):
        super().__init__(t);s.ns=n.NS(t);q=s.ns;x=(s.g-q.Tm)/1000;s.col=[]
        j=0;C=[]
        for k in(0,1):
            m=q.R[:,1]==k;sec=(m&(q.R[:,5]==1)).any();a=[(1.,0),(1.,1)]+([(0.,0)] if sec else [])+([(-.5,1)] if sec and q.fl[k] else []);s.col.append((j,a));j+=len(a)
        s.xx=x
    def nu(s,c,k):j,a=s.col[k];return sum(c[j+i]*f*(s.xx if p else 1.) for i,(f,p) in enumerate(a))
    def dl(s,p):
        q=s.ns;m=o.curveg(p,q.x,q.k,*q.S['P']) if p is not None else np.zeros(len(q.x));c=q.S_@((q.y-m)*q.w);x=s.g-q.Tm
        return [s.nu(c,k)+(o.curveg(p,x,np.full(len(x),k),*q.S['P']) if p is not None else 0.) for k in(0,1)]
    def bestK(s,P,e,ta,om,qa,lim=20.):
        q=s.ns;a0=o.curveg((P,e,ta,om,0.,qa),q.x,q.k,*q.S['P']);a1=o.curveg((P,e,ta,om,1.,qa),q.x,q.k,*q.S['P'])-a0;pr=lambda v:(lambda z:z-q.Q.T@(q.Q@z))(v*q.w);a,b=pr(a1),pr(q.y-a0);return float(np.clip((a@b)/(a@a+1e-30),0,499.005*(lim*(P/365.25)**2)**(1/3)))
    def test(s,F,ninv=1000):
        M=[s.dl(F['best']),s.dl(None)]+[s.dl(r[:6]) for r in F['rivals']];Z=np.array([s.chi(*m,full=True)[0] for m in M]);bad=np.flatnonzero((abs(Z)>5).all(0))[:3];s.keep=np.setdiff1d(np.arange(len(s.g)),bad);c=[float(s.chi(*m)) for m in M];_,co=s.chi(*M[0],full=True);Dn=gl.design(s.g,s.S,*M[0],s.sl,s.Tm)[:,1:];ine=[int((Dn[:,j]<-.25).sum()) for j in range(Dn.shape[1])];rng=np.random.default_rng(11);X=[]
        for _ in range(ninv):
            P=float(np.exp(rng.uniform(np.log(100),np.log(6000))));v=(P,rng.uniform(0,.8),rng.uniform(),rng.uniform(0,2*np.pi));qa=rng.uniform(.35,.65);X.append(s.chi(*s.dl((*v,s.bestK(*v,qa),qa))))
        return dict(t=s.t,n=len(s.keep),left_out=len(bad),in_eclipse=int((Dn<-.25).any(1).sum()),per_kind=ine,noise=float(s.sg),depths=(co[1:]/co[0]).tolist(),best=c[0],steady=c[1],rivals=[(r[0],x) for r,x in zip(F['rivals'],c[2:])],inv=np.array(X))
