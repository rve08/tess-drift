import requests,pathlib
from astropy.io import fits
import numpy as np
out=pathlib.Path("cache/odd_eclipses/scanangle/tess")
u="https://tessebs.villanova.edu/static/catalog/lc_data/tic0285339013.fits"
r=requests.get(u,timeout=180); print(r.status_code,len(r.content),r.content[:10])
if r.status_code==200 and r.content[:6]==b"SIMPLE":
    p=out/"285339013_teb.fits"; p.write_bytes(r.content)
    h=fits.open(p); print(len(h),[(x.name,x.data.shape if x.data is not None else None) for x in h])
    for i,x in enumerate(h):
        if x.data is not None and hasattr(x.data,"columns"): print(i,x.columns.names)
    print(h[1].header)
