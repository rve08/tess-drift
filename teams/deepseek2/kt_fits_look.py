import pathlib, glob
import numpy as np
from astropy.io import fits
ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers/tess")
for f in sorted(ROOT.glob("*/*.fits")):
    try:
        with fits.open(f) as h:
            d = h[1].data
            hdr = h[0].header
            print("=====", f.parent.name, f.name, "nrows", len(d))
            keep = ["SECTOR", "TSTART", "TSTOP", "INSTRUME", "TELESCOP", "OBJECT", "TICID", "RADIUS", "TEFF", "TESSMAG", "CROWDSAP", "FLFRCSAP", "PCZERO", "MISSION", "CAMERA", "CCD", "PROVENANCE", "HLSPNAME", "VERSION", "EXPOSURE", "TIMEDEL", "TFORM", "OBSGAP"]
            print("   HDR:", {k: hdr.get(k) for k in keep if k in hdr})
            cols = list(d.columns.names)
            print("   COLS:", cols)
            t = np.asarray(d["TIME"], float)
            q = np.asarray(d["QUALITY"], int) if "QUALITY" in cols else np.zeros(len(d), int)
            fin = np.isfinite(t)
            print("   TIME range", np.nanmin(t), np.nanmax(t), "finite", int(fin.sum()), "quality0", int((q == 0).sum()), "nan time", int((~fin).sum()))
            for c in cols:
                if c in ("TIME", "QUALITY"):
                    continue
                a = np.asarray(d[c], float)
                good = np.isfinite(a) & (q == 0)
                if good.sum() > 0:
                    med = np.median(a[good]); ok = good & (a != med)
                    print("     %-22s median %.5g  std %.4g  min %.5g max %.5g  q0 median %.5g" % (c, med, np.std(a[good]), np.min(a[good]), np.max(a[good]), med))
            print("   EXT:", [(x.name, getattr(x, "header", {}).get("EXTNAME")) for x in h[1:]])
    except Exception as e:
        print("ERR", f, repr(e)[:200])
