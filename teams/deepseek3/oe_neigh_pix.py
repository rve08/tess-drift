import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
n=pd.read_csv("cache/odd_eclipses/gaia/neighbours_2arcmin_sep.csv")
tgt=n[n.sep_arcsec<0.01].iloc[0]; print("target G",tgt.phot_g_mean_mag)
for sec in [7,34,88,111]:
    h=fits.open(f"cache/odd_eclipses/tesscut/s{sec:04d}.fits"); w=WCS(h[2].header)
    x0,y0=w.all_world2pix([[tgt.ra,tgt.dec]],0)[0]
    print("== S",sec,"target px",round(x0,2),round(y0,2))
    px=w.all_world2pix(n[["ra","dec"]].values,0)
    d=np.hypot(px[:,0]-x0,px[:,1]-y0)
    for i in np.argsort(d)[:12]:
        if d[i]>6.5: break
        r=n.iloc[i]
        print(f"  {r.source_id} sep {r.sep_arcsec:6.1f}\" G {r.phot_g_mean_mag:5.2f} pix ({px[i,0]:5.2f},{px[i,1]:5.2f}) dist {d[i]:4.2f}px")
