"""ASAS-SN test of the 750 d orbit of TIC 32000625. Follows 'analysis' in predictions.json."""
import csv,sys,json,numpy as np
from orbit import *
Q=json.load(open('predictions.json'));Mo={}
for n,m in Q['models'].items():Mo[n]=dict(q=np.array([m['P'],m['e'],m['Tperi'],m['w']]),C=[np.array(m['coef'])])
J=Mo['joint_orbit'];P0,e0,T0,w0=J['q']
z=np.load('shape.npz');ps=float(z['ps'])
def prof(d,x,y):
    f=np.interp(d,x,y,left=0,right=0);g=np.interp(d,x,np.gradient(y,x),left=0,right=0);return f,g
def ecl(ph):
    d1=(ph+.5)%1-.5;d2=(ph-ps+.5)%1-.5;return prof(d1,z['pd'],z['pm'])+prof(d2,z['sd'],z['sm'])
def load(mask=0x617,block=180.):
    R=[r for r in csv.DictReader(l for l in open('../raw/asassn_32000625.csv') if l[0]!='#')]
    T=np.array([float(r['bjd']) for r in R])-2457000;m=np.array([float(r['mag'] or 'nan') for r in R]);q=np.array([int(r['quality']) for r in R])
    band=np.array([r['band'] for r in R]);cam=np.array([r['camera'] for r in R]);det=np.array([r['detected']=='1' for r in R])
    k=det&np.isfinite(m)&((q&mask)==0);T,m,band,cam=T[k],m[k],band[k],cam[k];o=np.argsort(T);T,m,band,cam=T[o],m[o],band[o],cam[o]
    keep=np.zeros(len(T),bool)                      # running median per camera, +-20 days; the star itself spans about .1 mag
    for c in set(cam):
        i=np.where(cam==c)[0]
        for a in i:
            n=i[np.abs(T[i]-T[a])<20];dm=m[a]-np.median(m[n]);keep[a]=(len(n)>4)&(dm>-.10)&(dm<.20)
    T,m,band,cam=T[keep],m[keep],band[keep],cam[keep]
    return T,m,band,cam,np.floor((T-T.min())/block).astype(int)
def onehot(lab):
    u=sorted(set(lab));return np.array([[l==x for x in u] for l in lab],float)
class Fit:
    def __init__(s,data,model=J,harm=2,wave_fn=None):
        s.T,s.m,s.band,s.cam,s.bl=data;c=model['C'][0]
        s.lin=c[0]+c[1]*(s.T-tm)/TS                                        # TESS clock correction, held fixed
        s.w=wave(s.T,model) if wave_fn is None else wave_fn(s.T)
        ph=((s.T-T0)/P0+.5)%1-.5;s.oph=ph;s.gap=(ph>-.243)&(ph<.127);s.ph0=(s.T-p0-s.lin/86400)/PIN
        lab=[f'{a}{b}' for a,b in zip(s.cam,s.bl)];lb=[f'{a}{b}' for a,b in zip(s.band,s.bl)]
        Z=onehot(lab);H=onehot(lb);p=2*np.pi*s.ph0
        s.base=np.hstack([Z]+[H*f(h*p)[:,None] for h in range(1,harm+1) for f in(np.cos,np.sin)])
        s.B=onehot(s.band);v=np.r_[0,np.cumsum(np.diff(s.T)>.02)];s.visit=v
        s.sig=np.ones(len(s.T))*.015
    def solve(s,cols,x0=None,wt=None,it=14,huber=2.5):
        """cols: matrix n x k with d(delay)/d(parameter), parameters start at x0. Gauss-Newton, robust weights."""
        k=cols.shape[1];x=np.zeros(k) if x0 is None else np.array(x0,float);wt=np.ones(len(s.T)) if wt is None else wt
        a=np.ones((s.B.shape[1],2));rob=np.ones(len(s.T));old=None
        for i in range(it):
            f1,g1,f2,g2=ecl(s.ph0-(cols@x)/86400/PIN)
            slope=-((s.B@a[:,0])*g1+(s.B@a[:,1])*g2)/86400/PIN
            D=np.hstack([s.base,s.B*f1[:,None],s.B*f2[:,None],cols*slope[:,None]]);W=np.sqrt(wt*rob)/s.sig
            y_=s.m+slope*(cols@x);A=D*W[:,None];c=np.linalg.lstsq(A,y_*W,rcond=None)[0]
            nb=s.base.shape[1];n=s.B.shape[1];a=np.c_[c[nb:nb+n],c[nb+n:nb+2*n]];new=c[nb+2*n:];r=(s.m-D@c+slope*(cols@x)) if False else y_-D@c
            rob=np.minimum(1,huber/np.maximum(np.abs(r)/s.sig,1e-9));dx=np.max(np.abs(new-x));x=new
            if dx<.01*max(1,1) and i>3:break
        s.res=r;s.depth=a;s.rob=rob;return x
    def setnoise(s,cols):
        for _ in range(3):
            s.solve(cols)
            for c in set(s.cam):
                i=s.cam==c;s.sig[i]=1.4826*np.median(np.abs(s.res[i]))
    def loss(s):
        u=np.abs(s.res)/s.sig;return float(np.sum(np.where(u<2.5,u*u,2*2.5*u-2.5**2)))
    def boot(s,cols,n=400,seed=1,x0=None):
        rng=np.random.default_rng(seed);nv=s.visit.max()+1;out=[]
        for _ in range(n):
            w=np.bincount(rng.integers(0,nv,nv),minlength=nv)[s.visit].astype(float)
            out.append(s.solve(cols,x0=x0,wt=w))
        return np.array(out)
