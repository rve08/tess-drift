from bv_get import *
import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from astropy.timeseries import LombScargle
from astropy.time import Time
from scipy.optimize import least_squares
def read(n):return d.read(R/(n+'.csv'))
def bt(x):return Time(2455197.5+x,format='jd',scale='tcb').tdb.jd-2457000
def light(raw=False,ffi=False):
    for (t,s,tag),f in sorted(l.files()):
        if s not in [7,34,61,88] or (s==61 and tag!=('ffi' if ffi else 'qlp')):continue
        q=d.fits.getdata(R/f['productFilename'],1)
        x=q['TIME']
        col='SAP_FLUX' if raw else next(k for k in ['PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX'] if k in q.names)
        y=q[col].astype(float)
        j=np.isfinite(x+y)&(q['QUALITY']==0)
        yield s,x[j],y[j]/np.median(y[j]),round(86400*np.median(np.diff(x[j])))
if __name__=='__main__':
    a=np.hstack([np.array([x,y]) for s,x,y,c in light()])
    x,y=a
    f=np.linspace(2/2.686,2/2.678,4001)
    p=2/f[np.argmax(LombScargle(x,y).power(f))]
    print(p)
    for s,x,y,c in light():
        idx=(((x-1500)/p)%1*160).astype(int)
        r=1-np.array([np.median(y[idx==j]) for j in range(160)])
        print(s,len(x),c,x[0],x[-1],np.percentile(y,[1,99]),[(i,round(float(r[i]),4),sum(r[(i+np.arange(-27,28))%160]>r[i]/2)) for i in find_peaks(gaussian_filter1d(r,2),distance=43)[0]])
