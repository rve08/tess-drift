from astropy.io import fits
import numpy as np
for f in ["lc/QLP_0007.fits","lc/QLP_0034.fits","lc/QLP_0088.fits","lc/TARS_0007.fits","lc/TARS_0034.fits","lc/TARS_0088.fits","lc/T16_0007.fits","lc/TGLC_0007.fits","lc/GSFC-ELEANOR-LITE_0007.fits"]:
    h = fits.open("cache/odd_eclipses/"+f, memmap=False)
    d = h[1].data; print("==",f, "cols", list(h[1].columns.names)[:20])
    print("  TIME", np.nanmin(d["TIME"]), np.nanmax(d["TIME"]), "n", len(d))
    for c in ["FLUX","SAP_FLUX","PDCSAP_FLUX","CORR_FLUX","aperture_flux","cal_aper_flux","psf_flux"]:
        if c in h[1].columns.names:
            print("   ", c, "median", np.nanmedian(d[c]), "5%", np.nanpercentile(d[c],5), "min", np.nanmin(d[c]))
    if "QUALITY" in h[1].columns.names:
        q=np.asarray(d["QUALITY"]).astype(np.int64); import collections; print("   Q", collections.Counter(q.tolist()).most_common(6))
    if "TESS_flags" in h[1].columns.names:
        q=np.asarray(d["TESS_flags"]).astype(np.int64); print("   TESS_flags top", sorted(zip(*np.unique(q,return_counts=True)), key=lambda x:-x[1])[:5])
