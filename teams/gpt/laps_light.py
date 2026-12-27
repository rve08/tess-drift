from laps_data import *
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
def pars(tic):
    return [(float(stars[tic]['T0_'+a+'_btjd']),float(stars[tic]['pair_'+a+'_d'])) for a in 'AB']
def mad(y):return 1.4826*np.median(abs(y-np.median(y)))
def peaks(tic):
    print(tic,pars(tic))
    for key in pick(tic):
        t,y,c=curve(key)
        z=gaussian_filter1d(y,max(.5,.015/c))
        k=find_peaks(-z,distance=.2/c,prominence=max(.001,4*mad(np.diff(y))/np.sqrt(2*max(1,.035/c))))[0]
        k=k[z[k]<np.median(y)-.001]
        print(key[1],key[2],round(c*86400),round(t.min()),round(t.max()),'rms',round(mad(np.diff(y))*1000/1.414,2),'n',len(k))
        for j in sorted(sorted(k,key=lambda j:z[j])[:23]):
            print('%9.4f %5.1f '%(t[j],(1-z[j])*1000),*['%.4f'%(((t[j]-ep)/p+.2)%1-.2) for ep,p in pars(tic)])
if __name__=='__main__':
    for tic in ids:peaks(tic)
