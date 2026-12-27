from d3_get import *
import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from scipy.ndimage import median_filter,gaussian_filter1d
from scipy.signal import find_peaks
a,b=load()
D=86400
def light(t,s,k,raw=False):
    p=b[t,s,k]
    h=d.fits.getheader(p)
    g=stars[t]
    assert abs(h['RA_OBJ']-float(g['ra']))<.002 and abs(h['DEC_OBJ']-float(g['dec']))<.002
    q=d.fits.getdata(p,1)
    col='SAP_FLUX' if raw else next(v for v in ['PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX'] if v in q.names)
    x=q['TIME'].astype(float); y=q[col].astype(float)
    if s>=102:
        # Use exposure IDs and on-board times, never the light-curve timestamps.
        cut=d.fits.getdata(l.g.root/f'cut{s}.fits',1)
        z=cut['TIME']-cut['TIMECORR']
        ids=q['CADENCENO']; cc=ids[0]+np.rint((z-z[0])*432).astype(int)
        assert ids[-1]==cc[-1] and np.isin(ids,cc).all()
        z=z[np.searchsorted(cc,ids)]
        assert np.ptp((x-z)*D)<.1
        u,v=np.radians([float(g['ra']),float(g['dec'])])
        n=[np.cos(u)*np.cos(v),np.sin(u)*np.cos(v),np.sin(v)]
        grid=np.arange(z.min()-1,z.max()+1,.03)
        xyz=get_body_barycentric('earth',Time(2457000+grid,format='jd',scale='tdb')).xyz.to_value('m')
        x=z+np.interp(z,grid,np.dot(n,xyz))/299792458/D
    good=(q['QUALITY']==0)&np.isfinite(x+y)
    cad=round(np.median(np.diff(x[good]))*D)
    return x[good],y[good]/np.median(y[good]),cad
def series(t,raw=False):return {s:light(t,s,k,raw) for u,s,k in sectors(a) if t==u}
def init(t):
    g=stars[t]
    return float(g['pair_period_d']),float(g['main_eclipse_btjd'])
if __name__=='__main__':
    for t in sid:
        P,T=init(t)
        L=series(t)
        print(t,[(s,len(q),c) for s,(q,y,c) in L.items()])
        x,y=np.hstack([np.array([q,y]) for q,y,c in L.values()])
        u=((x-T)/P+.2)%1
        f=np.array([np.median(y[(u*600).astype(int)==j]) for j in range(600)])
        r=gaussian_filter1d(1-f,2,mode='wrap')
        k=find_peaks(r,distance=42,prominence=.0002)[0]
        print([(round(i/600-.2,5),round(r[i],5),round(sum(r[(i+np.arange(-60,61))%600]>r[i]*.5)*P/1200,4)) for i in k],np.percentile(y,[1,50,95]))
