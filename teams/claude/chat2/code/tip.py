
import numpy as np,glob,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.optimize import least_squares
def load(tic):
    L={}
    for f in sorted(glob.glob(f'/home/claude/rv/eyes/lcall/{tic}/*.fits')):
        n=f.split('/')[-1][:-5].split('_');s,pr,ex=int(n[0][1:]),n[1],int(n[2]);d=fits.open(f);h=d[1].header;d=d[1].data;q=np.array(d['QUALITY']);q=q&~4096 if pr=='QLP' else q
        for kind,col in({'SPOC':(('SAP','SAP_FLUX'),('PDC','PDCSAP_FLUX')),'TESSSPOC':(('TS','SAP_FLUX'),),'QLP':(('QLP','SAP_FLUX'),)}[pr]):
            t=np.array(d['TIME'],float);y=np.array(d[col],float);k=np.isfinite(t+y)&(q==0);t,y=t[k],y[k]/np.median(y[k])
            if ex==120: b=np.floor(t*360).astype(int);u,i=np.unique(b,return_inverse=True);m=np.bincount(i);t,y=np.bincount(i,t)/m,np.bincount(i,y)/m
            L[kind,s]=(t,y,ex if ex>200 else 200,h.get('CROWDSAP'))
    return L
def ecl(t,P,T): return (t-T+P/2)%P-P/2
def find(L,P0,kind='QLP'):   # period, main and second mid times, from all sectors
    T=np.concatenate([v[0] for k,v in L.items() if k[0]==kind]);Y=np.concatenate([v[1] for k,v in L.items() if k[0]==kind]);b=None
    for P in P0+np.arange(-1.5e-3,1.5e-3,2.5e-5):
        p=(T/P)%1;i=np.floor(p*150).astype(int);m=np.array([np.median(Y[i==j]) for j in range(150)]);z=m.min()
        if b is None or z<b[0]: b=(z,P,m)
    P,m=b[1:];i=int(m.argmin());far=[j for j in range(150) if min(abs(j-i),150-abs(j-i))>12];j=min(far,key=lambda q:m[q]);return P,(i+.5)/150*P,(j+.5)/150*P,m[i],m[j]
def cut(L,kind,P,T0,W):   # every eclipse divided by a line through the light beside it
    O=[]
    for (k,s),(t,y,ex,cr) in L.items():
        if k!=kind: continue
        x=ecl(t,P,T0);c=np.round((t-T0)/P).astype(int)
        for n in np.unique(c[abs(x)<W*2.6]):
            i=(c==n)&(abs(x)<W*2.6);o=i&(abs(x)>W*1.25);need=.75*2*2.6*W*86400/ex
            if i.sum()<need or (x[o]<0).sum()<3 or (x[o]>0).sum()<3: continue
            q=np.polyfit(x[o],y[o],1);O.append((s,np.median(t[i]),x[i],1-y[i]/np.polyval(q,x[i]),ex))
    return O
SH=np.linspace(-.5,.5,9)
class Tem:   # template: symmetric-free cubic nodes, smeared by the exposure
    def __init__(S,O,W,n=33): S.W=W;S.g=np.linspace(-1.25*W,1.25*W,n);S.v=np.zeros(n);S.O=O;S.par=[[0.,0.,0.] for _ in O]
    def __call__(S,x,ex,p):   # p: shift, ln depth, ln length
        return np.exp(p[1])*np.mean([np.interp((x-p[0]+a*ex/86400)/np.exp(p[2]),S.g,S.v,left=0,right=0) for a in SH],0)
    def build(S,par):
        A=[];B=[];n=len(S.g)
        for o,p in zip(S.O,par):
            x,y,ex=o[2],o[3],o[4];M=np.zeros((len(x),n))
            for a in SH: u=np.clip((x-p[0]+a*ex/86400)/np.exp(p[2]),S.g[0],S.g[-1]);j=np.clip(np.searchsorted(S.g,u)-1,0,n-2);f=(u-S.g[j])/(S.g[j+1]-S.g[j]);r=np.arange(len(x));M[r,j]+=(1-f)/len(SH);M[r,j+1]+=f/len(SH)
            k=abs(x)<1.25*S.W;w=np.sqrt(ex/200.);A.append(M[k]*np.exp(p[1])*w);B.append(y[k]*w)
        A=np.concatenate(A);B=np.concatenate(B);D=np.diff(np.eye(n),2,axis=0)*.02;Z=np.eye(n)[[0,-1]]*30;w=np.ones(len(B))
        for _ in range(5): q=np.linalg.lstsq(np.r_[A*w[:,None],D,Z],np.r_[B*w,np.zeros(len(D)+2)],rcond=None)[0];r=B-A@q;s=1.48*np.median(abs(r));w=1/np.sqrt(np.maximum(1,abs(r)/2/s))
        S.v=q
def run(O,W,it=3,nb=60,seed=0):
    T=Tem(O,W);S=sorted({o[0] for o in O});par={s:np.zeros(3) for s in S};rng=np.random.default_rng(seed)
    def fit(idx,p0,w=None):
        def f(p):
            r=[]
            for m,i in enumerate(idx): s,t,x,y,ex=O[i];k=abs(x)<1.25*W;r.append((y[k]-T(x[k],ex,p))*np.sqrt(ex/200.)*(1 if w is None else w[m]))
            return np.concatenate(r)*1e3
        return least_squares(f,p0,x_scale=[.002,.02,.02],loss='soft_l1',f_scale=2.,max_nfev=25)
    I={s:[i for i,o in enumerate(O) if o[0]==s] for s in S}
    for k in range(it):
        T.build([par[o[0]] for o in O]);
        for s in S: par[s]=fit(I[s],par[s]).x
        m=np.median([par[s] for s in S],0)
        for s in S: par[s]=par[s]-np.r_[0,m[1:]]
    T.build([par[o[0]] for o in O]);R=[]
    for s in S:
        r=fit(I[s],par[s]);C=np.linalg.inv(r.jac.T@r.jac)*(2*r.cost/max(1,len(r.fun)-3));B=[fit([i],r.x).x for i in I[s]];sd=np.sqrt(np.diag(C));sc=np.std(B,0,ddof=1)/np.sqrt(len(B)) if len(B)>1 else sd;R.append((s,np.mean([O[i][1] for i in I[s]]),len(I[s]),*r.x,*np.maximum(sd,sc*.7)))
    return np.array(R),T
def slope(t,y,e):   # per year, with extra scatter so that chi2 per value is 1; robust
    x=(t-np.average(t,weights=e**-2))/365.25;j=0.
    for _ in range(30):
        w=1/np.hypot(e,j);X=np.c_[np.ones(len(x)),x]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];r=(y-q[0]-q[1]*x)*w;c=(r**2).sum()/(len(x)-2)
        if c<=1.02: break
        j=np.sqrt(j*j+np.median(e)**2*(c-1)*.5)
    return q[1],np.sqrt(np.linalg.inv(X.T@X)[1,1]),j
