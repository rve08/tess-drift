"""Search for single negative events in the eight assigned systems. Units ppt throughout."""
from r3_fit import *
from measure import data,mad
from fetch import products,filename
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
import warnings
obs={(o['target_name'],o['sequence_number']):filename(o) for o in products()}
widths=[20,60,120,240,480,720]
def mask(tic,s,t):
    d=inner[tic];p=float(d['period'])
    keep=np.ones(len(t),bool)
    for k in 'ps':
        shift=next((float(r['oc_seconds'])/86400 for r in timings if r['tic']==tic and int(r['sector'])==s and r['type']==k),0)
        dt=((t-float(d[k])-shift)/p+.5)%1-.5
        w=float(d[k+'_hwhm'])*max(1.7,11**(1/float(d[k+'_exponent'])))
        keep&=abs(dt)>w+.005/p
    return keep
def raw(tic,s,t):
    with fits.open(obs[tic,s]) as hd:
        D=hd[1].data
        j=np.searchsorted(np.where(np.isfinite(D['TIME']),D['TIME'],1e5),t) if np.isfinite(D['TIME']).all() else None
        if j is None:
            ok=np.flatnonzero(np.isfinite(D['TIME']))
            j=ok[np.searchsorted(D['TIME'][ok],t-1e-7)]
        assert np.max(abs(D['TIME'][j]-t))<1e-6
        y=D['SAP_FLUX'][j].astype(float)
        return y/np.nanmedian(y),D['SAP_BKG'][j].astype(float),float(hd[1].header.get('CROWDSAP',1))
def residual(t,y,p):
    # Interpolate OTHER cycles only. Smooth the phase template slightly.
    offsets=np.arange(1,min(17,int(np.ptp(t)/p)+1))
    u=t[:,None]+p*np.r_[-offsets,offsets]
    j=np.searchsorted(t,u).clip(1,len(t)-1)
    mat=np.where((t[j]-t[j-1]<.004)&(u>=t[0])&(u<=t[-1]),np.interp(u,t,y),np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        model=np.nanmedian(mat,axis=1)
    ok=np.isfinite(model)
    if not ok.any():return (y-np.nanmedian(y))*1000
    return (y-gaussian_filter1d(np.interp(t,t[ok],model[ok]),1.2))*1000
def scan(t,r,keep,dt,err):
    # Test every cadence. Each shoulder spans one box width.
    j=np.searchsorted(t,t[:,None]+np.array([-1.5,-.5,.5,1.5])*dt/1440)
    n=np.diff(np.r_[0,np.cumsum(keep)][j],axis=1)
    clip=max(12*mad(r[keep]),20*err)
    sums=np.r_[0,np.cumsum(np.where(keep,np.clip(r,-clip,clip),0))]
    l,b,h=(np.diff(sums[j],axis=1)/np.maximum(n,1)).T
    good=(n[:,1]>=.78*dt/2)&(n[:,0]>=.45*dt/2)&(n[:,2]>=.45*dt/2)&keep
    depth=(l+h)/2-b
    if sum(good)<100:return
    sigma=max(mad(depth[good]),err*np.sqrt(3/dt))
    z=np.where(good,depth/sigma,-np.inf)
    return z,depth,sigma,l-b,h-b
def med(t,r,keep,tc,dt):
    u=(t-tc)*1440/dt
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        return np.array([np.nanmedian(r[keep&(abs(u-a)<=.5)]) for a in [-1,0,1]])
def contrast(v):return (v[0]+v[2])/2-v[1]
def search(tic):
    rows=[];stats=[]
    p=float(inner[tic]['period'])
    for s,(t,y,err) in data(tic).items():
        keep=mask(tic,s,t)
        r=residual(t,y,p)
        sap,bg,crowd=raw(tic,s,t)
        a=residual(t,sap,p)
        for dt in widths:
            result=scan(t,r,keep,dt,1000*np.median(err))
            if result is None:continue
            z,depth,sigma,left,right=result
            stats.append(dict(tic=tic,sector=s,width=dt,sigma=sigma,n=sum(np.isfinite(z)),n_good=len(t),outside=sum(keep),min_z=min(z[np.isfinite(z)]),max_z=max(z)))
            for _ in range(3):
                i=z.argmax()
                if not np.isfinite(z[i]):break
                tc=t[i]
                v=med(t,r,keep,tc,dt)
                rows.append(dict(tic=tic,sector=s,btjd=tc,width=dt,z=z[i],depth=depth[i],median=contrast(v),left=left[i],right=right[i],SAP=contrast(med(t,a,keep,tc,dt)),crowd=crowd,
                    bg_in=med(t,bg,keep,tc,dt)[1],bg_med=np.nanmedian(bg),bg_change=contrast(med(t,bg,keep,tc,dt)),phase=((tc-float(inner[tic]['p']))/p)%1))
                z[abs(t-tc)<dt/1440]=-np.inf
    return sorted(rows,key=lambda a:-a['z']),stats
if __name__=='__main__':
    allrows=[];allstats=[]
    for tic in TICS:
        rows,stats=search(tic)
        print(tic,len(set(r['sector'] for r in stats)),flush=True)
        for d in rows[:3]:print(' '.join(str(round(float(x),3)) for x in d.values()),flush=True)
        allrows+=rows;allstats+=stats
    save('r3_boxes.csv',allrows);save('r3_noise.csv',allstats)
