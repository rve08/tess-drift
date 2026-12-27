from lens_pool import *
from astropy.time import Time
from scipy.optimize import least_squares
from astropy.io import fits
from repair_qlp import corrected
from astropy.coordinates import get_body_barycentric,SkyCoord
from functools import lru_cache
def mad(x):return np.median(abs(x-np.median(x)))*1.4826
@lru_cache(None)
def props(s):
    r=eb[s];p=1/float(r['frequency'])
    ep=Time(float(r['ref'])+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    return p,ep+p*np.array([float(r['ph1']),float(r['ph2'])]),np.array([float(r['dur1']),float(r['dur2'])])
def curves(file,sec,tag,raw=False):
    data=fits.getdata(file,1);t=data.TIME.astype(float);cad=np.nanmedian(np.diff(t))
    if tag=='qlp' and sec in [14,15,80,85,99,100,101,102,103,104]:t=corrected(file,sec,data)
    if tag=='qlp' and sec==105:
        h=fits.getheader(file);n=SkyCoord(h['RA_OBJ'],h['DEC_OBJ'],unit='deg').cartesian.xyz.value
        g=np.arange(np.nanmin(t)-1,np.nanmax(t)+2)
        t=t+np.interp(t,g,n@get_body_barycentric('earth',Time(2457000+g,format='jd',scale='tdb')).xyz.to_value('au'))*499.004784/86400
    col=next(k for k in ['PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX'] if k in data.names)
    keys=[col,'SAP_FLUX']
    if not raw and col+'_SML' in data.names and col+'_LAG' in data.names:keys=[col+'_SML',col+'_LAG']
    for i,k in enumerate(keys):
        y=data[k].astype(float);ok=np.isfinite(t+y)&(data.QUALITY==0)&(y>0)
        if ok.sum()<40:continue
        yield i,k,t[ok],y[ok]/np.median(y[ok]),cad
def estimate(t,y,cad,p,ep,w,sep,precise=False):
    x=((t-ep+p/2)%p-p/2)
    lim=p*min(.205,.46*sep,max(.060,w*1.16))
    ok=abs(x)<lim
    n=np.rint((t[ok]-ep)/p)
    a=x[ok]/lim;b=y[ok]
    if len(b)<20:return None
    # centre seed from robust median flux in phase bins
    bins=np.floor((a+1)*20).astype(int)
    prof=np.array([np.median(b[bins==j]) if np.any(bins==j) else np.nan for j in range(40)])
    if not np.any(np.isfinite(prof[10:30])):return
    idx=np.nanargmin(prof[10:30])+10
    center=(idx+.5)/20-1
    base=np.median(b[abs(a)>.76]) if sum(abs(a)>.76)>3 else np.median(b)
    if base<=0:return
    b=b/base
    depth=min(.95,max(.001,1-prof[idx]/base))
    sig=max(.00015,.707*mad(np.diff(y)))/base
    # Average short cadence samples into narrow phase bins for fitting only
    def shrink(a,b):
        if len(a)<450 or precise:return a,b,np.ones_like(a)
        key=np.floor((a+1)*160).astype(int)
        order=key.argsort();u,k,count=np.unique(key[order],return_index=True,return_counts=True)
        return np.add.reduceat(a[order],k)/count,np.add.reduceat(b[order],k)/count,np.sqrt(count)
    xx,yy,weight=shrink(a,b)
    width=min(1.,max(.14,w*.52*p/lim))
    m=9 if cad/lim>.02 else 3
    d=(np.arange(m)+.5)/m-.5
    def model(z,x):
        t0,W,h,D,C,S,Q=z
        f=np.abs((x[:,None]-t0)+d*cad/lim)*2/W
        return C+S*x+Q*x**2-D*np.exp(-np.log(2)*f**h).mean(axis=1)
    def res(z):return (model(z,xx)-yy)*weight
    low=max(.035,cad*.65/lim)
    if low>=1:return
    z0=[center,max(width,low+.01),2.3,depth,1,0,0]
    f=least_squares(res,z0,bounds=([-.6,low,1.3,0,.4,-.5,-.4],[.6,1.48,8,1.3,1.7,.5,.4]),loss='soft_l1',f_scale=sig*2,x_scale='jac',max_nfev=100)
    if not f.success or f.active_mask[:2].any():return
    dt,W,h,D,C,S,Q=f.x
    rr=model(f.x,a)-b
    scatter=max(sig,mad(rr))
    J=f.jac
    cov=np.linalg.pinv(J.T@J)
    # per-eclipse and local 0.1-width blocks supply independent error estimates
    J0=np.array([(model(f.x+np.eye(7)[j]*1.e-5,a)-model(f.x,a))*1.e5 for j in range(7)]).T
    wt=1/np.hypot(1,rr/(scatter*2))
    infl=(J0@np.linalg.pinv(J0.T@(wt[:,None]*J0))[:,:2])*(wt*rr)[:,None]
    errs=[np.maximum(0,np.diag(cov)[:2])*scatter**2]
    for g in [n,n*1000+np.floor((a+1)/max(.02,W*.12))]:
        i=np.unique(g,return_inverse=True)[1]
        errs.append(np.array([np.sum(np.bincount(i,weights=v)**2) for v in infl.T]))
    et,ew=np.sqrt(np.max(errs,axis=0))*lim
    dips=sum((abs(a-dt)<W*.6))
    nc=sum(all(np.any((n==k)&(abs(a-dt-c*W)<.36*W)) for c in [-.44,.44]) for k in np.unique(n))
    if D<2*scatter or D<.001 or dips<5 or nc<1 or W>1.45 or ew>W*lim*.5:return
    return [np.mean(t),nc,dt*lim*1440,et*1440,W*lim*1440,ew*1440,D/C,h,scatter,sig,lim]
def measure(s,sec,tag,file,precise=False):
    p,ep,w=props(s);sep=abs((ep[1]-ep[0])/p);sep=min(sep,1-sep)
    out=[]
    for i,col,t,y,c in curves(file,sec,tag,precise):
        for j in [0,1]:
            z=estimate(t,y,c,p,ep[j],w[j],sep,precise)
            if z is None:err(s,'length fit',f'sector {sec} {col} eclipse {j} coverage, SNR or fit limits')
            else:out.append(dict(zip('sid sec ap col dip t count dt et width ew depth shape scatter sigma lim'.split(),[s,sec,i,col,j,*z])))
    return out
if __name__=='__main__':
    for tic,s in stars.items():
        rows=[]
        for file in sorted((Path('cache/tri')/tic).glob('*qlp*fits')):
            sec=int(re.search('s([0-9]{4})-',file.name)[1])
            rows+=measure(s,sec,'qlp',file,True)
            if rows:save('other_'+tic+'_sectors.csv',rows)
        print(tic,len(rows),flush=True)
