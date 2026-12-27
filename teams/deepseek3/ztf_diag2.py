from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
P=0.25804628
raw=np.genfromtxt(ROOT/'cache/ztf_lightcurve_from_deepseek2_irsa.csv',delimiter=',',names=True,dtype=None,encoding=None)
mjd=np.asarray(raw['mjd'],float); btjd=mjd-56999.5; mag=np.asarray(raw['mag'],float); magerr=np.asarray(raw['magerr'],float); catflags=np.asarray(raw['catflags'],int); filt=np.asarray(raw['filtercode']).astype(str)
n=np.round((btjd-1819.161)/154.73); dist=np.abs(btjd-(1819.161+n*154.73))
for f in ['zg','zr']:
    sel=(filt==f)&(catflags==0)&np.isfinite(mag)&np.isfinite(magerr)&(magerr>0)&(magerr<0.15)&(dist>0.75)
    t=btjd[sel]; m=mag[sel]; e=magerr[sel]
    flux=10**(-0.4*(m-np.median(m)))
    sig=0.4*np.log(10)*flux*e
    w=1/sig**2
    ph=(t/P-0.033925)%1.0
    print('\n',f,'N',len(t),'median err',np.median(e),'flux mean',flux.mean())
    for deg in [0,1,2,3,4]:
        cols=[((t-np.mean(t))/1000.0)**k for k in range(deg+1)]
        for k in range(1,9):
            ww=2*np.pi*k*ph; cols += [np.cos(ww),np.sin(ww)]
        X=np.column_stack(cols)
        sw=np.sqrt(w)
        c,*_=np.linalg.lstsq(X*sw[:,None],flux*sw,rcond=None)
        amp=np.hypot(c[deg+1+0],c[deg+2+0])  # h1 indices deg+1,deg+2; h2 starts deg+3
        amps=[float(np.hypot(c[deg+2*k-1],c[deg+2*k])) for k in range(1,9)]
        r=flux-X@c
        chi=np.sum(w*r**2)/(len(t)-X.shape[1])
        print(' deg',deg,'h1,h2,h4',np.round([amps[0],amps[1],amps[3]],5),'amps',np.round(amps,5),'chi2red',chi)
