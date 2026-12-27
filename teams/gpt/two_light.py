from two_data import *
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d,median_filter
paths={k:root/r['productFilename'] for k,r in files() if (root/r['productFilename']).exists()}
def pick(tic,alt=False):
    for s in sorted({k[1] for k in paths if k[0]==tic}):
        order=['qlp','ffi','spoc'] if alt else ['spoc','ffi','qlp']
        yield next((tic,s,j) for j in order if (tic,s,j) in paths)
def curve(key,raw=False):
    with fits.open(paths[key]) as h:
        a=h[1].data
        col=next(c for c in (['SAP_FLUX'] if raw else ['PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX','SAP_FLUX']) if c in a.names)
        t,y=a.TIME.astype(float),a[col].astype(float)
        k=(a.QUALITY==0)&np.isfinite(t+y)&(y>0)
        t,y=t[k],y[k]
        i=np.argsort(t)
        t,y=t[i],y[i]
        cad=np.median(np.diff(t))
        y=y/np.median(y)
        return t,y,cad
