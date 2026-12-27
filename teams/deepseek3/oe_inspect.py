from astropy.io import fits
import numpy as np, glob
for f in sorted(glob.glob("cache/odd_eclipses/tesscut/s*.fits")):
    h = fits.open(f)
    print("==", f, [ (x.name, x.data.shape if x.data is not None else None) for x in h])
    print(h[1].columns.names)
    d = h[1].data
    print(" n", len(d), "time", np.nanmin(d["TIME"]), np.nanmax(d["TIME"]), "median", np.nanmedian(d["TIME"]))
    print(" hdr", {k:h[0].header.get(k) for k in ["SECTOR","TSTART","TSTOP","CAMERA","CCD","CDELT1","CDELT2","CRVAL1","CRVAL2","CRPIX1","CRPIX2"]})
    print(" aperture", h[2].data if len(h)>2 else None)
