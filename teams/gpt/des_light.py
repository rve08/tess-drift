from des_epoch import *
from lens_fit import curves,mad,fits
from astropy.wcs import WCS
from astropy.time import Time
import numpy as np
from scipy.ndimage import median_filter
from concurrent.futures import ProcessPoolExecutor
import warnings
warnings.filterwarnings('ignore',category=UserWarning)
data=json.loads((D/'mast.json').read_text())
def readzip(r,file):
    with fits.open(file) as h:
        a=h[1].data;w=WCS(h[2].header)
        px,py=w.all_world2pix(num(r,'ra_g'),num(r,'dec_g'),0)
        x0=h[1].header['1CRV4P']+px
        if not (45<=x0<2092):raise ValueError('off active silicon')
        t=a.TIME.astype(float);m=a.FLUX.astype(float)
        y,x=np.indices(m.shape[1:]);R=np.hypot(x-px,y-py)
        ok=(a.QUALITY==0)&np.isfinite(t)&np.isfinite(m).all(axis=(1,2))
        t=t[ok];m=m[ok]
    ref=np.median(m,axis=0)
    sky=(R>2.5)&(ref<np.percentile(ref,50))
    if sky.sum()<6:sky=(R>2)&(ref<np.percentile(ref,70))
    bg=np.median(m[:,sky],axis=1);m-=bg[:,None,None]
    f=m[:,R<1.46].sum(axis=1)
    if np.median(f)<=0:raise ValueError('no positive source')
    return t,f/np.median(f)
def clean(t,y,k):
    c=np.nanmedian(np.diff(t))
    # median on a 1.8 day baseline using gridded bins to avoid large kernels
    x=np.floor((t-t[0])*20).astype(int);n=np.bincount(x);a=n>0
    b=np.bincount(x,weights=y)[a]/n[a];x0=np.where(a)[0]
    trend=median_filter(b,37,mode='nearest')
    h=y-np.interp(x,x0,trend)
    keep=np.isfinite(t+h)&(abs(h)<max(.012,10*mad(h)))
    if keep.sum()<100:raise ValueError('too few clean points')
    return np.c_[t[keep],h[keep],np.full(keep.sum(),k)]
def task(r):
    s=r['source_id'];m=data[s]
    q=[(k,tag,Path(old.get(name,Path('cache/length/lc')/name))) for _,k,tag,name in m['items']]
    if not q:q=[(int(f.stem.split('_')[1]),'cut',f) for f in D.glob(s+'_*.zip')]
    a=[]
    for k,tag,f in q:
        out=D/(s+f'_sec{k}.npy')
        if out.exists():a.append(np.load(out));continue
        try:
            if tag=='cut':t,y=readzip(r,f)
            else:_,_,t,y,c=next(curves(f,k,tag,True))
            v=clean(t,y,k);np.save(out,v);a.append(v)
        except Exception as e:fail(s,'TESS '+str(k),e)
    print(s,len(a),flush=True)
    if a:
        z=np.vstack(a);np.save(D/(s+'.npy'),z[z[:,0].argsort()])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(task,pick()))
