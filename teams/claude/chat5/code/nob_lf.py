# four-body model fitted to TESS sector times and to the ASAS-SN (and, if asked, Gaia) light itself
import sys;sys.path.insert(0,'code')
import nob_q as q,nob_o as o,numpy as np,pickle
from scipy.optimize import least_squares
class LF(q.Q4):
    def __init__(s,t,gaia=False,**k):
        super().__init__(t,**k);R=s.R;s.k=R[:,6]==0;s.RT=R[s.k];s.half=s.half[s.k];s.R=s.RT;s.wT=1/s.R[:,3];s.L=[];S=s.S;s.sl=[o.slide(S,k) for k in(0,1)]
        LC=o.survey(t)
        if gaia:
            import nob_gl;g=nob_gl.GL(t);s.gsg=g.sg;LC.append(('G',g.g,g.y/np.median(g.y[g.far])-1,np.full(len(g.g),g.sg)))
        for b in sorted({l[0] for l in LC}):
            T,y,e=(np.concatenate([l[i] for l in LC if l[0]==b]) for i in(1,2,3));n=np.zeros(len(T),bool)
            for k in(0,1):
                for ph,w,_ in S['sh'][k]:n|=abs(o.fo(T,S['T'][k]+ph*S['P'][k],S['P'][k]))<w*1.5+.07
            i=np.argsort(T);i=i[n[i]];s.L.append((b,T[i],y[i],e[i]))
        s.scale=[1.]*len(s.L);tt=np.concatenate([l[1] for l in s.L]) if s.L else R[:,0];s.ta,s.tb=min(R[:,0].min(),tt.min())-20,max(R[:,0].max(),tt.max())+20
    def parts(s,v):
        r=s.oc(v[:10] if len(v)==14 else np.r_[v[:10],v[14:]],True)
        if r is None:return None
        oo,T=r;c=v[10:14]*1000;x=(s.R[:,0]-s.Tm)/1000;k=s.R[:,1].astype(int);z=[(s.R[:,2]-oo-c[2*k]-c[2*k+1]*x)*s.wT];S=s.S
        for (b,t,y,e),sc in zip(s.L,s.scale):
            C=[]
            for p in(0,1):
                P,T0=S['P'][p],S['T'][p];m1=np.interp(t,T[p][0],T[p][1]);m2=np.interp(t,T[p][2],T[p][3]);cc=c[2*p]+c[2*p+1]*(t-s.Tm)/1000
                for j,(ph,w,qq) in enumerate(S['sh'][p]):C.append(-o.shape(o.fo(t,T0+((m1 if j==0 else m2)+cc)/86400+ph*P,P),w,qq,.001))
            A=np.array(C).T/e[:,None]/sc;f=np.linalg.lstsq(A,y/e/sc,rcond=None)[0];u=y/e/sc-A@np.maximum(f,0);z.append(np.clip(u,-6,6));s.f=getattr(s,'f',{});s.f[b]=f
        return z
    def res(s,v,pri=True):
        z=s.parts(v)
        if z is None:return np.full(len(s.R)+sum(len(l[1]) for l in s.L)+5,10.)
        e=np.hypot(v[7],v[8]);return np.r_[np.concatenate(z),(v[0]-v[1])/.4,(np.log(np.exp(v[0])+np.exp(v[1]))-s.lm)/s.sm,max(0,e-.8)*200,max(0,np.hypot(v[2],v[3])-.3)*100,max(0,np.hypot(v[4],v[5])-.3)*100]
    st=np.array([.01,.01,1e-3,1e-3,1e-3,1e-3,2e-4,3e-3,3e-3,5e-3,.01,.01,.01,.01,1e-2,1e-2,1e-2])
    def jac(s,v,*a):
        f0=s.res(v);J=np.empty((len(f0),len(v)))
        for i in range(len(v)):u=v.copy();u[i]+=s.st[i];w=v.copy();w[i]-=s.st[i];J[:,i]=(s.res(u)-s.res(w))/2/s.st[i]
        return J
    def begin(s,v):
        """constant and drift per pair from the TESS times"""
        v=np.asarray(v,float);oo=s.oc(v);x=(s.R[:,0]-s.Tm)/1000;c=[]
        for k in(0,1):m=s.R[:,1]==k;A=np.c_[np.ones(m.sum()),x[m]]*s.wT[m,None];c+=list(np.linalg.lstsq(A,(s.R[m,2]-oo[m])*s.wT[m],rcond=None)[0]/1000)
        return np.r_[v[:10],c,v[10:]]
    def fit(s,v,nf=25,rescale=True):
        for rnd in range(2 if rescale else 1):
            r=least_squares(s.res,v,x_scale=np.r_[[.2,.2,.01,.01,.01,.01,.005,.05,.05,.1,.1,.1,.1,.1],[.05]*(len(v)-14)],max_nfev=nf,jac=s.jac);v=r.x
            if rescale and rnd==0:
                z=s.parts(v);s.scale=[sc*max(np.sqrt(np.mean(u**2)),.5) for sc,u in zip(s.scale,z[1:])]
        z=s.parts(v);return 2*r.cost,v,[round(float((u**2).sum()),1) for u in z],r
