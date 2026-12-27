"""Quick look at the TESS light curves of one kill-ten TIC folded on its inner pair period."""
import glob
import sys

import numpy as np
import pandas as pd
from astropy.io import fits

TIC = sys.argv[1] if len(sys.argv) > 1 else "51172131"
PIN = sys.argv[2] if len(sys.argv) > 2 else None
if PIN is None:
    PIN = {"51172131": 0.354397, "272082148": 0.264103, "263306118": 0.393021,
           "450338244": 0.247140, "63219967": 0.280624, "383190695": 0.259167,
           "419472072": 0.442189, "24077360": 0.358835, "288549085": 0.392880,
           "243569925": 0.534202, "26271720": 0.333880}[TIC]
P = float(PIN)

for f in sorted(glob.glob(f"cache/kill_ten/tess/{TIC}/*.fits")):
    h = fits.open(f); x = h[1].data
    sect = h[0].header.get("SECTOR")
    prov = "QLP" if "qlp" in f.lower() else ("SPOC" if "spoc" in f.lower() else "?")
    cols = x.columns.names
    tcol = "TIME"
    t = np.array(x[tcol], float)
    q = np.array(x["QUALITY"], int) if "QUALITY" in cols else np.zeros(len(x), int)
    fluxc = None
    for c in ("PDCSAP_FLUX", "SAP_FLUX", "KSPSAP_FLUX", "DET_FLUX"):
        if c in cols:
            fluxc = c
            break
    y = np.array(x[fluxc], float)
    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
    t, y = t[m], y[m]
    med = np.median(y); fal = y / med - 1
    ph = (t / P) % 1
    # 100 phase bins
    nb = 100
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.array([np.median(fal[idx == k]) if (idx == k).sum() > 2 else np.nan for k in range(nb)])
    mx = np.nanmax(prof); mn = np.nanmin(prof)
    print(f"{prov} S{sect} n={len(t)} med={med:.1f} std={fal.std():.4f} min={fal.min():.4f} max={fal.max():.4f} "
          f"binmin={mn:.4f} at {np.nanargmin(prof) / nb:.3f} binmax={mx:.4f} at {np.nanargmax(prof) / nb:.3f}")
    h.close()
