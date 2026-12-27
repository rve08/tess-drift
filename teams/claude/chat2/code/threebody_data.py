# Build the light-curve data set: eclipse segments (10-min bins), third-star events, quiet data (3-h bins), Kepler Q12 event
import numpy as np,glob
from astropy.io import fits
E=np.load('../kep/ecl.npy');S=np.load('../kep/lc.npy',allow_pickle=True)
for f in sorted(glob.glob('../kep/tess20*_lc.fits'))[:3]:
    h=fits.open(f)[1].header;print('sector',fits.open(f)[0].header['SECTOR'],'CROWDSAP',h['CROWDSAP'],'FLFRCSAP',h['FLFRCSAP'])
def binup(t,f,w,s0):
    b=np.floor(t/w);u,i,c=np.unique(b,return_inverse=True,return_counts=True);tt=np.bincount(i,t)/c;ff=np.bincount(i,f)/c;ok=c>=max(1,.4*np.median(c));return tt[ok],ff[ok],c[ok]
seg=[];rows=[];sid=0;meta=[]
tc=list(E[E[:,4]<.01][:,0])+[2412.0645,3369.60,3545.72]
quiet=[]
for s in S:
    if s[0][0]!='T': continue
    sec=int(s[0][3:]);t=np.array(s[1],float);f=np.array(s[2],float);cad=np.median(np.diff(t))
    rms=np.median(np.abs(np.diff(f)))*1.4826/np.sqrt(2);inecl=np.zeros(len(t),bool)
    for c in tc:
        w=.55 if abs(c-3508.41)<.1 else .33
        m=np.abs(t-c)<w
        inecl|=np.abs(t-c)<.3 if w<.5 else np.abs(t-c)<.5
        if m.sum()*cad<.25: continue
        a,b,n=binup(t[m],f[m],10/1440,rms);e=np.hypot(rms/np.sqrt(n),4.5e-4)
        for x in zip(a,b,e): rows.append((*x,sid,0))
        meta.append((sid,sec,c));sid+=1
    q=~inecl;tq,fq=t[q],f[q]
    # detrend quiet part by running median 1.5 d of hourly bins
    a,b,n=binup(tq,fq,1/8.,rms);d=np.array([np.median(b[np.abs(a-x)<1.]) for x in a]);good=np.array([(np.abs(a-x)<1.).sum()>5 for x in a]);quiet+= [(x,y/z,1.0e-3) for x,y,z,g in zip(a,b,d,good) if g]
nT=sid
# Kepler
for f in sorted(glob.glob('../kep/kplr*llc.fits')):
    h=fits.open(f);d=h[1].data;t=d['TIME'].astype(float)+2454833-2457000;s=d['SAP_FLUX'].astype(float);g=np.isfinite(s)&np.isfinite(t);t=t[g];s=s[g]
    m=np.abs(t+989.92)<1.2
    if m.any():
        r=s[m]/np.median(s[m][np.abs(t[m]+989.92)>.5]);e=np.full(m.sum(),4e-4)
        for x in zip(t[m],r,e): rows.append((*x,sid,1))
        meta.append((sid,-12,-989.92));sid+=1
    k=np.abs(t+989.92)>.6;tq,fq=t[k],s[k];a,b,n=binup(tq,fq,1/8.,0);dd=np.array([np.median(b[np.abs(a-x)<1.]) for x in a]);r=b/dd
    # edges of gaps are unreliable: keep points with neighbours on both sides
    good=np.array([((a>x-1)&(a<x)).sum()>3 and ((a<x+1)&(a>x)).sum()>3 for x in a]);quiet+=[(x,y,2.5e-4) for x,y,g in zip(a,r,good) if g]
rows=np.array(rows);quiet=np.array(sorted(quiet));np.savez('data.npz',rows=rows,quiet=quiet,meta=np.array(meta),rv=np.loadtxt('../in/26542657.txt'))
print('eclipse points',len(rows),'segments',sid,'quiet points',len(quiet),'quiet scatter Kepler',np.std(quiet[quiet[:,0]<0][:,1]).round(6),'TESS',np.std(quiet[quiet[:,0]>0][:,1]).round(6),'lowest Kepler quiet',np.sort(quiet[quiet[:,0]<0][:,1])[:5])
