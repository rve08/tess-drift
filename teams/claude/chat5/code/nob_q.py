# four-body fit of the season/sector times of both pairs
import sys,ctypes;sys.path.insert(0,'code')
from nob_o import *
from scipy.optimize import least_squares
_L=ctypes.CDLL('code/qb.so');_d=ctypes.POINTER(ctypes.c_double);_i=ctypes.POINTER(ctypes.c_int)
def nb(p,t0,ta,tb,h,nm=30000):
    p=np.asarray(p,float);pr=np.empty(nm,np.int32);ty=np.empty(nm,np.int32);to=np.empty(nm);dm=np.empty(nm);n=_L.run(p.ctypes.data_as(_d),ctypes.c_double(t0),ctypes.c_double(ta),ctypes.c_double(tb),ctypes.c_double(h),nm,pr.ctypes.data_as(_i),ty.ctypes.data_as(_i),to.ctypes.data_as(_d),dm.ctypes.data_as(_d));return pr[:n],ty[:n],to[:n],dm[:n]
class Q4:
    """flat: all orbits edge on in one plane. v: ln mA, ln mB, hA,kA, hB,kB, ln Po, ho, ko, lo  (+ tilt terms when flat=False)"""
    def __init__(s,t,R=None,extra=0.,ratio=(.9,.9)):
        s.t=t;s.S=fit_(t);r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'));s.R=r['R'] if R is None else R;s.Tm=r['Tm'];s.ratio=ratio;R=s.R;s.w=1/np.hypot(R[:,3],extra);s.ta,s.tb=R[:,0].min()-60,R[:,0].max()+60;s.h=min(s.S['P'])/18
        s.t0=s.Tm;s.half=np.where(R[:,6]==1,45.,14.);s.P=[];s.lam=[]
        N=[]
        for k in(0,1):
            m=R[:,1]==k
            if m.any():N+=[m*1.,m*(R[:,0]-s.Tm)/1000]
        s.Q,_=np.linalg.qr(np.array(N).T*s.w[:,None]);s.dof=len(R)-len(N)-10
    def par(s,v):
        mA,mB=np.exp(v[0]),np.exp(v[1]);qA,qB=s.ratio;p=[mA/(1+qA),mA*qA/(1+qA),mB/(1+qB),mB*qB/(1+qB)]
        for k in(0,1):
            h,c=v[2+2*k],v[3+2*k];e=np.hypot(h,c);w=np.arctan2(h,c);P=s.S['P'][k]
            # main eclipse of body 0 (body 1 in front, z<0): true longitude w+nu=-pi/2 (z = r sin(w+nu) sin i)
            nu=-np.pi/2-w;E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2));M=E-e*np.sin(E);tE=s.S['T'][k];p+=[P,e,w,M+2*np.pi*(s.t0-tE)/P,np.pi/2,0.]
        h,c=v[7],v[8];e=np.hypot(h,c);w=np.arctan2(h,c);p+=[np.exp(v[6]),e,w,v[9]-w,np.pi/2,0.]
        if len(v)>10:p[8]+=0;p[15]+=v[10];p[20]+=v[11];p[21]+=v[12]
        return p
    def oc(s,v,full=False):
        pr,ty,to,dm=nb(s.par(v),s.t0,s.ta,s.tb,s.h);R=s.R;o=np.zeros(len(R));T={}
        for k in(0,1):
            P,T0=s.S['P'][k],s.S['T'][k];t1=np.sort(to[(pr==k)&(ty==0)]);t2=np.sort(to[(pr==k)&(ty==1)])
            if len(t1)<5:return None
            i0=np.argmin(abs(t1-T0));n1=np.arange(len(t1))-i0;ph=s.S['sh'][k][1][0] if len(s.S['sh'][k])>1 else .5
            # number the second eclipses by the main one before them
            n2=np.searchsorted(t1,t2)-1-i0;a1=t1-T0-n1*P;a2=t2-T0-(n2+ph)*P
            if full:T[k]=(t1,a1*D,t2,a2*D,dm[(pr==k)&(ty==0)])
            for j,(tt,aa) in enumerate(((t1,a1),(t2,a2))):
                c=np.r_[0,np.cumsum(aa)];m=np.flatnonzero((R[:,1]==k)&(R[:,5]==j));A=np.searchsorted(tt,R[m,0]-s.half[m]);B=np.searchsorted(tt,R[m,0]+s.half[m]);o[m]=(c[B]-c[A])/np.maximum(B-A,1)*D
        return (o,T) if full else o
    def res(s,v,pri=True):
        o=s.oc(v)
        if o is None:return np.full(len(s.R)+5,1e3)
        z=(s.R[:,2]-o)*s.w;z=z-s.Q@(s.Q.T@z);e=np.hypot(v[7],v[8]);return np.r_[z,(v[0]-v[1])/.4,(np.log(np.exp(v[0])+np.exp(v[1]))-s.lm)/s.sm,max(0,e-.8)*200,max(0,np.hypot(v[2],v[3])-.3)*100,max(0,np.hypot(v[4],v[5])-.3)*100]
    lm=np.log(8.);sm=.5
    def fit(s,v,nf=25):
        r=least_squares(s.res,v,x_scale=np.r_[[.2,.2,.01,.01,.01,.01,.005,.05,.05,.1],[.05]*(len(v)-10)],diff_step=None,max_nfev=nf,method='trf',jac=s.jac);return 2*r.cost,r.x,r
    def jac(s,v,*a):
        f0=s.res(v);st=np.r_[[.01,.01,1e-3,1e-3,1e-3,1e-3,2e-4,3e-3,3e-3,5e-3],[1e-2]*(len(v)-10)];J=np.empty((len(f0),len(v)))
        for i in range(len(v)):u=v.copy();u[i]+=st[i];J[:,i]=(s.res(u)-f0)/st[i]
        return J
    def start(s,p,rng=None):
        """from a light-travel+gravity orbit (P,e,tau,om,K,qa): A's delay = +qa K (cx sin w+..): outer vector B-A has argument om+pi seen from A..."""
        P,e,tau,om,K,qa=p;ec=[0,0,0,0]
        for k in(0,1):
            if len(s.S['sh'][k])>1:ec[2*k+1]=0.;c=np.pi/2*(s.S['sh'][k][1][0]-.5);ec[2*k+1]=-c
        w=om+np.pi;l=w+2*np.pi*(0-tau);M=np.exp(s.lm);return np.array([np.log(M*(1-qa)),np.log(M*qa),*ec,np.log(P),e*np.sin(w),e*np.cos(w),l])
