"""Check alternate TESS reductions (T16, TGLC) against QLP SAP for the two stars."""
from astropy.io import fits
import glob
import numpy as np

PAR = {"C": (299.1096473811832, 1066.9315845819356),
       "W": (308.42112979300754, 944.38583502702)}

for tag in ("C", "W"):
    P, T = PAR[tag]
    print("=" * 30, tag)
    for f in sorted(glob.glob(f"cache/giant/tess/{tag}/*.fits")):
        n = f.split("/")[-1]
        h = fits.open(f)
        x = h[1].data
        cols = x.columns.names
        if "TIME" in cols:
            t = np.array(x["TIME"], float)
        elif "time" in cols:
            t = np.array(x["time"], float)
        else:
            print(n[:70], "no time", cols); h.close(); continue
        # find flux and quality columns
        fluxcols = [c for c in cols if any(k in c.upper() for k in ("FLUX", "SAP", "PDC", "DET"))]
        qcols = [c for c in cols if "QUALITY" in c.upper()]
        print("--", n[:70], "n", len(x), "cols", cols[:20])
        q = np.array(x[qcols[0]], int) if qcols else np.zeros(len(x), int)
        for fc in fluxcols:
            y = np.array(x[fc], float)
            m = np.isfinite(t) & np.isfinite(y) & (q == 0 if qcols else True)
            if m.sum() < 10:
                continue
            med = np.median(y[m])
            if med == 0:
                continue
            print("   ", fc, "n", m.sum(), "std", round(float(np.std(y[m] / med)), 5),
                  "min", round(float(np.min(y[m] / med)), 4), "max", round(float(np.max(y[m] / med)), 4))
        h.close()
