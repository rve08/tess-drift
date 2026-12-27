from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
h = fits.open("cache/odd_eclipses/tesscut/s0007.fits")
print([k for k in h[2].header.keys() if any(s in k for s in ["CR","CD","PC","CT","NAX","AP","SIP"])][:60])
print({k:h[2].header.get(k) for k in ["CRVAL1","CRVAL2","CRPIX1","CRPIX2","CD1_1","CD1_2","CD2_1","CD2_2","CTYPE1","CTYPE2"]})
print("ext2 hdr", {k:h[2].header.get(k) for k in ["NAXIS1","NAXIS2","SECTOR"]})
try:
    w = WCS(h[2].header)
    print("pix2world center", w.all_pix2world([[5,5],[5.5,5]], 0))
    print("world2pix", w.all_world2pix([[114.797556102384,-1.87146847967556]],0))
except Exception as e: print("WCS err", e)
print("h0 hdr wcs keys", [k for k in h[0].header.keys() if any(s in k for s in ["CRVAL","CRPIX","CDELT","CTYPE","PC"])][:30])
print("median image")
print(np.round(np.nanmedian(h[1].data["FLUX"],axis=0),0).astype(int))
