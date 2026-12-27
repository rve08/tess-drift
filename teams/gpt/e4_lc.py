from e4_get import *
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import median_filter,gaussian_filter1d
from scipy.signal import find_peaks
def read(f):return list(csv.DictReader(x for x in open(f) if not x.startswith('#')))
tic=targets();ids=[r['GAIA'] for r in tic]
eb=[next(x for x in read(D/'vari_eclipsing_binary.csv') if x['source_id']==s) for s in ids]
orb=[next(x for x in read(D/'nss_two_body_orbit.csv') if x['source_id']==s and float(x['period'])>5) for s in ids]
pin=[1/float(x['frequency']) for x in eb]
def epoch(i,u):
 r=orb[i];p,e,w,tp=[float(r[k]) for k in ['period','eccentricity','arg_periastron','t_periastron']]
 v=np.deg2rad(u-w);E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
 return 936.875+tp+p*(E-e*np.sin(E))/(2*np.pi)
def mad(y):return 1.4826*np.median(abs(y-np.median(y)))
def get(i,f):
 r=tic[i]
 with fits.open(f) as h:
    x,y=WCS(h[2].header).all_world2pix(r['ra'],r['dec'],0)
    a=h[1].data;t=a.TIME.astype(float);m=a.FLUX.astype(float)
    ok=(a.QUALITY==0)&np.isfinite(t)&np.isfinite(m).all(axis=(1,2))
    t=t[ok];m=m[ok]
 Y,X=np.indices(m.shape[1:]);R=np.hypot(X-x,Y-y)
 ref=np.median(m,axis=0);sky=(R>3)&(ref<np.percentile(ref,55))
 bg=np.median(m[:,sky],axis=1);m-=bg[:,None,None]
 return t,m,R,X-x,Y-y,bg
def remove(t,y,p):
 order=(t%p).argsort();z=y[order]
 w=max(5,int(len(t)*.005)//2*2+1)
 b=median_filter(z,w,mode='wrap')
 return y-b[order.argsort()]
def curves(i):
 for f in D.glob(T[i]+'_*.zip'):
    j=int(f.stem.split('_')[1]);t,m,R,dx,dy,bg=get(i,f)
    out=[t,bg]
    for rad in [1.4,.95,2.1]:
        y=m[:,R<rad].sum(axis=1);y=y/np.median(y)
        out.extend([y,remove(t,y,pin[i])])
    yield j,np.array(out)
if __name__=='__main__':
 for i in range(4):
    p=float(orb[i]['period']);print('target',i,pin[i],p,epoch(i,90),epoch(i,270))
    for j,(t,bg,y,z,*_) in sorted(curves(i)):
        np.save(D/f'lc{i}_{j}',np.array([t,bg,y,z,*_]))
        cad=np.median(np.diff(t));s=median_filter(z,max(3,int(.14/cad)//2*2+1))
        m=find_peaks(-s,distance=int(.7/cad))[0];m=m[s[m].argsort()[:2]]
        print(j,round(float(t.min()),2),round(float(t.max()),2),round(float(mad(z)),4),np.round(t[m],3),np.round(s[m],4),np.round([min(abs((t-epoch(i,u)+p/2)%p-p/2)) for u in [90,270]],1))
