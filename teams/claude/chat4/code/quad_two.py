# claude4: remove eclipsing pair 1 sector by sector (robust folded curve), look at what is left.
import numpy as np,glob,re,sys,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
def load(tic,kind='spoc',col='PDCSAP_FLUX'):
    o={}
    for f in glob.glob(f'lc/{tic}_{kind}_*.fits'):
        s=int(re.search(r'_(\d+)\.fits',f)[1]); d=fits.open(f)[1].data
        if col not in d.names: continue
        q=(d['QUALITY']&(4095 if kind=='qlp' else 65535))==0; t=d['TIME'][q].astype(float); y=d[col][q].astype(float); k=np.isfinite(t+y)&(y>0); t,y=t[k],y[k]
        if len(t)>500: o[s]=(t,y/np.median(y))
    return dict(sorted(o.items()))
def binmed(ph,y,n,w=None):
    i=(ph*n).astype(int)%n; m=np.full(n,np.nan)
    o=np.argsort(i); ii=i[o]; yy=y[o]; e=np.searchsorted(ii,np.arange(n+1))
    for b in range(n):
        if e[b+1]-e[b]>=3: m[b]=np.median(yy[e[b]:e[b+1]])
    g=np.isfinite(m); return np.interp(np.arange(n),np.flatnonzero(g),m[g],period=n)
def curve(ph,m): n=len(m); return np.interp(ph*n-.5,np.arange(-1,n+1),np.r_[m[-1],m,m[0]])
def trend(t,y,w):                          # running median in time, broken at gaps
    out=np.empty_like(y); br=np.flatnonzero(np.diff(t)>.3)+1
    for a in np.split(np.arange(len(t)),br):
        tt,yy=t[a],y[a]; g=np.arange(tt[0],tt[-1]+w/4,w/4); m=np.array([np.median(yy[np.abs(tt-x)<w/2]) if (np.abs(tt-x)<w/2).sum()>5 else np.nan for x in g]); k=np.isfinite(m)
        out[a]=np.interp(tt,g[k],m[k]) if k.sum()>1 else np.median(yy)
    return out
def clean(D,P1,T1,P2=None,T2=None,w=.7,nb=300,it=5,half2=None):
    """returns per sector (t, residual after pair 1 and slow trend) ; if P2 given its eclipses are masked when building the model of pair 1"""
    R={}
    for s,(t,y) in D.items():
        p1=((t-T1)/P1)%1; dt=np.median(np.diff(t))*1440; n=nb if dt<4 else 120 if dt<12 else 48; tr=np.ones_like(y); ok=np.ones(len(t),bool)
        if P2: p2=((t-T2)/P2+.5)%1-.5; ok=np.abs(p2)*P2>half2; ok&=np.abs(np.abs(p2)-.5)*P2>half2
        for _ in range(it): m=binmed(p1[ok],(y/tr)[ok],n); r=y/curve(p1,m); q=np.where(ok,r,np.nan); tr=trend(t[ok],r[ok],w); tr=np.interp(t,t[ok],tr)
        r=y/curve(p1,m)/tr-1; sg=1.4826*np.median(np.abs(r-np.median(r))); R[s]=(t,r,sg)
    return R
def bls(R,Pmin,Pmax,durs=(.04,.08,.12),sign=1,exclude=None,ov=3):
    """box search on residuals binned to 10 min: returns period, SNR arrays (best over phase and duration)"""
    T=[];Y=[];W=[]
    for s,(t,r,sg) in R.items():
        k=np.abs(r)<max(8*sg,.05); b=np.floor(t[k]*144).astype(int); u,i=np.unique(b,return_inverse=True); c=np.bincount(i); m=np.bincount(i,np.clip(r[k],-.05,.05))/c; T.append((u+.5)/144);Y.append(m);W.append(c/sg**2)
    T,Y,W=map(np.concatenate,(T,Y,W)); Y=-sign*(Y-np.average(Y,weights=W)); base=np.ptp(T); f=np.arange(1/Pmax,1/Pmin,min(durs)/ov/base*1.0); return T,Y,W,f
