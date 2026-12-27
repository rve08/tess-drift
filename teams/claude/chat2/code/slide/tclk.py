
import sys;sys.path.insert(0,'/home/claude/rv/sl');sys.path.insert(0,'/mnt/user-data/uploads/tess-drift/teams/claude/chat4/qlp_clock')
from verd import *
from astropy.io import fits
from scipy.signal import savgol_filter
from qlp_time import true_time
BAD=(14,15,80,85,99,100,101,102,103,104)
def tess(tic,P,tm,chunk=6.,H=10,D='/home/claude/rv/sl/tess/lc/'):
    """seconds late against the ASAS-SN beat (P, tm), per chunk of days"""
    r=BY[tic];TT=[];YY=[];SS=[]
    for f in sorted(glob.glob(D+f'{tic}/s*.fits')):
        sec=int(os.path.basename(f)[1:5]);h=fits.open(f);d=h[1].data
        if sec>200: continue
        t=np.array(d['TIME'],float);y=np.array(d['PDCSAP_FLUX' if 'PDCSAP_FLUX' in d.names else ('DET_FLUX' if 'DET_FLUX' in d.names else 'KSPSAP_FLUX')],float);q=np.array(d['QUALITY']).astype(int)&~4096
        if 'QLP' in f and sec in BAD:
            c=np.array(d['CADENCENO']);t=true_time(sec,c,float(r['ra']),float(r['dec']))
        k=np.isfinite(t+y)&(q==0);t,y=t[k],y[k]
        if len(t)<300: continue
        y=y/np.median(y);b=max(60,300/86400) ;dt=np.median(np.diff(t));n=max(1,int(round(1800/86400/dt/3)));m=len(t)//n*n
        t=t[:m].reshape(-1,n).mean(1);y=y[:m].reshape(-1,n).mean(1)
        TT.append(t+1802.5);YY.append(y);SS.append(np.full(len(t),sec))
    t,y,s=map(np.concatenate,(TT,YY,SS));bl=np.floor(t/chunk).astype(int);ids=[];lab=np.full(len(t),-1)
    for i,(a,b) in enumerate(sorted(set(zip(s,bl)))):
        j=(s==a)&(bl==b)
        if j.sum()>=60: lab[j]=len(ids);ids.append((a,b))
    k=lab>=0;t,y,s,lab=t[k],y[k],s[k],lab[k];n=len(ids);B=np.zeros((len(t),2*n));
    for i in range(n): j=lab==i;B[j,2*i]=1;B[j,2*i+1]=t[j]-t[j].mean()
    late=np.zeros(len(t));w=np.ones(len(t));sh=np.zeros(n)
    # start: align each chunk by its own two lowest waves with the first
    def des(ph): z=tau*ph[:,None]*np.arange(1,H+1);return np.c_[np.sin(z),np.cos(z)],np.c_[np.cos(z)*tau*np.arange(1,H+1),-np.sin(z)*tau*np.arange(1,H+1)]
    ph=(t-tm)/P
    for i in range(n):
        j=lab==i;z=np.sum((y[j]-y[j].mean())*np.exp(-2j*tau*ph[j]));a=np.angle(z)/(2*tau)  # twice per lap wave
        if i==0: a0=a
        x=-(a-a0);x=(x+.25)%.5-.25;sh[i]=x;late[j]=x
    for it in range(25):
        h,d=des(ph-late);A=np.c_[B,h]*w[:,None];c=np.linalg.lstsq(A,y*w,rcond=None)[0];r=y-np.c_[B,h]@c;sd=1.4826*np.median(abs(r-np.median(r)));w=1/np.sqrt(1+(r/sd/3)**2);g=-(d@c[2*n:])
        for i in range(n):
            j=lab==i;gg=g[j]-np.mean(g[j]);dx=np.sum(gg*w[j]**2*r[j])/np.sum((gg*w[j])**2);dx=np.clip(dx,-.02,.02);sh[i]+=dx;late[j]=sh[i]
    out=[]
    for i in range(n):
        j=lab==i;out.append((t[j].mean(),sh[i]*P*86400,sd/np.sqrt(np.sum(g[j]**2))*P*86400,ids[i][0]))
    return np.array(out)
def predict(tic,o):
    s=S(tic);s.nb=0;s.sa,s.sr=o['sa'],o['sr'];s.plx0=o['ALL']['plx'];p=np.array(o['p_zero']);s.p=p;s.C=dict(E=[0,0,0,o['tied']['A']]);s.reclock();s.se=o['se'];_,C=s.parts(p,'SPE',True);cE=C['E'];q=(p[0]*1000,*p[1:4]);t0=asas(tic)
    # same tm as in clock(): mean time of the kept points
    _,_,_,c,b=t0;k=np.zeros(len(c),bool)
    for x in np.unique(c):
        i=c==x
        if i.sum()>=60: k|=i
    tm=t0[0][k].mean();z=lambda t:(t-3500)/1000
    f=lambda t:cE[0]+cE[1]*z(t)+cE[2]*z(t)**2+cE[3]*shape(t,*q)[1];base=lambda t:cE[0]+cE[1]*z(t)+cE[2]*z(t)**2
    # the clock without any third star
    w=1/np.hypot(s.c['e'],s.se);c0=np.linalg.lstsq(s.O*w[:,None],s.c['y']*w,rcond=None)[0];nob=lambda t:c0[0]+c0[1]*z(t)+c0[2]*z(t)**2
    return s,tm,f,nob,cE
def test(tic,o):
    s,tm,f,nob,cE=predict(tic,o);x=tess(tic,s.c['P'],tm);r=[]
    P=s.c['P']*86400
    for F in (f,nob):
        d=x[:,1]-F(x[:,0]);d=(d+P/4)%(P/2)-P/4;m=np.median(d);d=(d-m+P/4)%(P/2)-P/4;r.append(d-np.median(d))
    return x,r,s,f,nob
