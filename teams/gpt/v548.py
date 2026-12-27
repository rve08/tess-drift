from pathlib import Path
import numpy as np,csv
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.signal import find_peaks
from scipy.optimize import minimize_scalar
D=86400
P=1.805227405468572
t0=1683.5606594572464
root=Path('cache/165310952')
rows={int(r['sector']):r for r in csv.DictReader(open('times_extended.csv')) if r['tic']=='165310952' and r['type']=='p'}
def waves(t,fs):
    a=2*np.pi*np.outer(t,fs)
    return np.column_stack([np.cos(a),np.sin(a)])
def fit(x,y):
    return np.linalg.lstsq(x.T@x,x.T@y,rcond=1e-13)[0]
def clean(s,sap=False):
    f=next(root.glob(f'*-s{s:04d}-*_lc.fits'))
    d=fits.getdata(f,1)
    t,y=d.TIME,d['SAP_FLUX' if sap else 'PDCSAP_FLUX'].astype(float)
    ok=(d.QUALITY==0)&np.isfinite(t+y)
    t,y=t[ok],y[ok]
    x=(t-t.mean())/14
    phi=((t-t0-float(rows[s]['oc_seconds'])/D)/P+.5)%1-.5
    scale=np.median(y[abs(abs(phi)-.25)<.08])
    y=y/scale-1
    a=waves(phi,np.arange(1,81))
    b=waves(phi,np.arange(1,22))
    X=np.column_stack([a,b*x[:,None],np.vander(x,4),np.maximum(0,x[:,None]-np.arange(-.85,.9,.13))**3])
    for i in range(2):
        r=y-X@fit(X,y)
        good=abs(r)<8*1.48*np.median(abs(r))
        X,t,y,phi,r=X[good],t[good],y[good],phi[good],r[good]
    return t,y,phi,scale,X,r
def scan():
    freq=np.arange(2,100,.002)
    spectra=[]
    for s in rows:
        t,y,phi,scale,X,r=clean(s)
        a=np.sqrt(4*LombScargle(t,r).power(freq,normalization='psd',method='fast')/len(t))
        spectra.append(a)
        print(s,len(t),round(scale),round(r.std()*1e6),freq[a.argmax()],round(a.max()*1e6))
    a=np.mean(spectra,axis=0)*1e6
    peaks=find_peaks(a,distance=20)[0]
    for i in sorted(peaks,key=lambda i:-a[i])[:25]:
        print('%9.4f %6.1f %6.1f %7.4f'%(freq[i],a[i],a[i]/np.median(a[abs(freq-freq[i])<1.5]),freq[i]-round(freq[i]*P)/P))
if __name__=='__main__': scan()

