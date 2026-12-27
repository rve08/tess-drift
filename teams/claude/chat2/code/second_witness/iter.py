"""second round: every clock measured with one shape (Gaia's, sharpened with the clocks of the first round), TESS too, so no offsets are left. Then one fit of speeds + positions + all modern clocks."""
import sys;sys.path.insert(0,'/home/claude/rv/w2')
from wit import *
import tclk,glob
from tclk import true_time,BAD
from astropy.io import fits
def tessraw(tic,ra,dec,skip=()):
    T_=[];M_=[];S_=[]
    for d in('/home/claude/rv/nh/tess/lc/','/home/claude/rv/sl/tess/lc/'):
        fs=sorted(glob.glob(d+f'{tic}/s*.fits'))
        if fs: break
    for f in fs:
        sec=int(os.path.basename(f)[1:5]);h=fits.open(f);d=h[1].data
        if sec>200 or sec in skip: continue
        t=np.array(d['TIME'],float);n=d.names;y=np.array(d['PDCSAP_FLUX' if 'PDCSAP_FLUX' in n else('DET_FLUX' if 'DET_FLUX' in n else 'KSPSAP_FLUX')],float);q=np.array(d['QUALITY']).astype(int)&~4096
        if 'QLP' in f and sec in BAD: t=true_time(sec,np.array(d['CADENCENO']),ra,dec)
        k=np.isfinite(t+y)&(q==0)&(y>0);t,y=t[k],y[k]
        if len(t)<300: continue
        dt=np.median(np.diff(t));b=max(1,int(round(1800/86400/dt/3)));m=len(t)//b*b;t=t[:m].reshape(-1,b).mean(1);y=y[:m].reshape(-1,b).mean(1);z=-2.5*np.log10(y/np.median(y));z-=np.polyval(np.polyfit(t-t.mean(),z,1),t-t.mean());T_.append(t+1802.5+19/86400);M_.append(z);S_+= [f's{sec}']*len(t)
    return (np.concatenate(T_),np.concatenate(M_),np.array(S_)) if T_ else None
def shape_with(s,f,delay,hmax=8):
    """Gaia's light curve shape when each visit's lateness is known: beat f (1/d), lateness in days against t0"""
    t,m=light(s);k=np.isfinite(m);t,m=t[k],m[k]-np.median(m[k]);t0=t.mean();w=np.ones(len(t));best=None
    for it in range(4):
        b=(1e99,)
        for H in(2,3,4,5,6,hmax):
            if 2*H+4>len(t)/3: continue
            h=np.arange(1,H+1);ph=tau*f*(t-t0-delay(t));X=np.c_[np.ones(len(t)),np.cos(ph[:,None]*h),np.sin(ph[:,None]*h)];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@c;v=len(t)*np.log(np.sum(w*r*r)/w.sum())+(2*H+3)*np.log(len(t))
            if v<b[0]: b=(v,H,c,r)
        _,H,c,r=b;sg=max(.0015,1.4826*np.median(abs(r-np.median(r))));w=1/(1+(r/sg/3)**2)
    return dict(t0=t0,f=f,H=H,c=c,t=t,m=m,sg=sg)
def round2(s,o1):
    """o1: first-round result with the ASAS-SN pieces (or the modern ones)"""
    F=o1['modern'][3];c=F['coef'];q=(F['P'],F['e'],F['w'],F['M0']);r=dict(tic=s['tic'])
    return r
def clocks(s,Tm,skip=()):
    out={}
    G,_=pieces(Tm,Tm['t'],Tm['m'],np.array(['G']*len(Tm['t'])),250.,5,10.);out['Gaia']=G
    p=W2+f"sn/{s['tic']}.csv"
    if os.path.exists(p):
        t,m,g_=readsn(s)
        if len(t)>=100:
            Y,_=pieces(Tm,t,m,g_,100.,12,30.);out['ASAS-SN']=Y
    x=tessraw(s['tic'],s['ra'],s['dec'],skip)
    if x is not None: Y,_=pieces(Tm,*x,30.,40,20.);out['TESS']=Y
    p=W2+f"a3/{s['tic']}.txt"
    if os.path.exists(p): t,m,g_,_=read3(s);Y,_=pieces(Tm,t,m,g_,100.,12,60.);out['ASAS-3']=Y
    half=43200/Tm['f'];ref=np.median(out['Gaia'][:,1])
    for k in out:
        if k!='ASAS-3': out[k][:,1]-=np.round((np.median(out[k][:,1])-ref)/half)*half
    return out
