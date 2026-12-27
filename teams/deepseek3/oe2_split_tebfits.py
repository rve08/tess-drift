from astropy.io import fits
import numpy as np, pandas as pd, pathlib
p=pathlib.Path("cache/odd_eclipses/scanangle/tess/285339013_teb.fits")
h=fits.open(p)
for ext in ["SPOC","TESS-SPOC","TARS"]:
    x=h[ext].data; t=np.asarray(x["times"],float); f=np.asarray(x["fluxes"],float); e=np.asarray(x["ferrs"],float)
    print(ext,"n",len(t),"range",np.nanmin(t),np.nanmax(t),"flux med",np.nanmedian(f),"min",np.nanmin(f),"ferr med",np.nanmedian(e))
    # gaps
    ts=np.sort(t[np.isfinite(t)]); gaps=np.where(np.diff(ts)>20)[0]
    print(" gaps>20d:",len(gaps),"chunks",len(gaps)+1,[(round(ts[a],1),round(ts[a+1],1)) for a in gaps[:20]])
    # save chunks for SPOC
    if ext=="SPOC":
        good=np.isfinite(t)&np.isfinite(f)&(f>0)
        t=t[good]; f=f[good]; e=e[good]
        order=np.argsort(t); t=t[order]; f=f[order]; e=e[order]
        cuts=np.where(np.diff(t)>20)[0]
        starts=np.r_[0,cuts+1]; ends=np.r_[cuts+1,len(t)]
        for j,(a,b) in enumerate(zip(starts,ends)):
            np.savez(f"cache/odd_eclipses/scanangle/tess/285339013_{9001+j}.npz",t=t[a:b],f=f[a:b],e=e[a:b],provenance="TESS-EB-SPOC",exptime=120.0)
            print(" chunk",j,len(t[a:b]),round(t[a],1),round(t[b-1],1))
