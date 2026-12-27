# eclipse times of both pairs, all four kinds of eclipse, other pair removed
import sys,pickle;sys.path.insert(0,'code')
from quad0 import *
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
import warnings;warnings.filterwarnings('ignore')
BAD={140328928:[108],207137124:[69]}
def sh(x,w,q):return np.where(abs(x)<w,1-abs(np.minimum(abs(x)/w,1))**q,0.)
def pr(t,c,w,q,ex):
    o=np.linspace(-.5,.5,7)*ex;return np.mean([sh(t-c+a,w,q) for a in o],0)
class Q:
    def __init__(s,t):
        s.t=t;s.L=[l for l in load(t) if l[0] not in BAD.get(t,[])];PA,TA,PB,TB=ST[t]
        # kinds: name, period, cycle offset; tim[kind][sector]=time offset against P,T0
        s.P={'A':PA,'B':PB};s.T={'A':TA,'B':TB};s.K={}
    def centres(s,kind,sec):
        p,ph,w,q,d,off=s.K[kind];P,T0=s.P[p],s.T[p];l=s.L[sec];n=np.arange(int((l[2][0]-T0)/P)-1,int((l[2][-1]-T0)/P)+2);return T0+(n+ph)*P+off[sec],n
    def model(s,sec,skip=()):
        l=s.L[sec];m=np.zeros(len(l[2]))
        for k,(p,ph,w,q,d,off) in s.K.items():
            if k in skip or not np.isfinite(off[sec]):continue
            for c in s.centres(k,sec)[0]:
                g=abs(l[2]-c)<w+.05
                if g.any():m[g]+=d[sec]*pr(l[2][g],c,w,q,l[4])
        return m
    def trend(s,sec,win=1.0):
        # running median on the light with the eclipses added back
        l=s.L[sec];y=l[3]+s.model(sec);T=l[2];o=np.empty(len(y));e=np.r_[0,np.flatnonzero(np.diff(T)>.3)+1,len(T)]
        for a,b in zip(e[:-1],e[1:]):n=max(5,int(win/l[4])|1);o[a:b]=median_filter(y[a:b],n,mode='nearest')
        return o
def eclipses(s,kind,sec,free=False,win=2.2,deg=2):
    """fit every eclipse of one kind in one sector on its own; the others are taken out with the model or avoided"""
    p,ph,w,q,d,off=s.K[kind];l=s.L[sec];T,y,ex=l[2],l[3],l[4];o=s.model(sec,(kind,));C,N=s.centres(kind,sec);R=[]
    for c,n in zip(C,N):
        k=abs(T-c)<w*win
        if k.sum()<8:continue
        x=T[k]-c;z=y[k]+o[k];ins=abs(x)<w
        if ins.sum()<max(3,.6*2*w/ex) or (x<-w).sum()<2 or (x>w).sum()<2:continue
        # avoid overlap with a big eclipse of the other pair
        if o[k][ins].max()>.35*max(d[sec],1e-3)*(1 if d[sec]>0 else 1) and o[k][ins].max()>.004:continue
        B=np.stack([x**j for j in range(deg+1)],1)
        def r(v):
            m=v[1]*pr(x,v[0],v[2] if free else w,v[3] if free else q,ex);b=np.linalg.lstsq(B,z+m,rcond=None)[0];return z+m-B@b
        b=None
        for s0 in(-.3*w,0,.3*w):
            try:f=least_squares(r,[s0,max(d[sec],.003)]+([w,q] if free else []),x_scale=[.01,.01]+([.02,1] if free else []),bounds=([-w,-.5]+([w*.5,.7] if free else []),[w,1.]+([w*2,12] if free else [])),max_nfev=60)
            except Exception:continue
            if b is None or f.cost<b.cost:b=f
        if b is None:continue
        sg=max(np.sqrt(2*b.cost/max(len(x)-5,1)),1e-6);CV=np.linalg.pinv(b.jac.T@b.jac)*sg**2;R.append((n,b.x[0]+off[sec],np.sqrt(CV[0,0]),b.x[1],np.sqrt(CV[1,1]),*b.x[2:]))
    return np.array(R)
def rob(v,e):
    m=np.median(v)
    for _ in range(20):
        sc=1.4826*np.median(abs(v-m)) if len(v)>2 else 0;w=1/np.hypot(e,sc+1e-6)**2*(abs(v-m)<5*np.hypot(e,sc)+1e-9);m=(w*v).sum()/w.sum()
    n=(w>0).sum();return m,max(np.sqrt(1/w.sum()),np.sqrt((w*(v-m)**2).sum()/w.sum()/max(n-1,1)) if n>1 else np.sqrt(1/w.sum())),n
def scan(s,p,ph,w,sec,centre,half=.25,ex_=()):
    """where is the dip? depth in a box of the expected length, folded in this sector only"""
    l=s.L[sec];P,T0=s.P[p],s.T[p];y=l[3]+s.model(sec,ex_)-s.tr[sec];x=((l[2]-T0-ph*P-centre+P/2)%P)-P/2;g=np.arange(-half,half,.004);v=[]
    for a in g:
        i=abs(x-a)<w*.5;v.append(-np.median(y[i]) if i.sum()>2 else -9)
    j=int(np.argmax(v));return centre+g[j],v[j]
