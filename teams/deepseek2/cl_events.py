"""Find individual eclipse events in TESS light curves of the two leads."""
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info
for tic in ["19492883", "455509774"]:
    print("\n####", tic, "P_in", info()[tic]["P_in"])
    for r in primary_tess(tic):
        t, y = r["t"], r["y"]
        med = np.median(y); sig = 1.4826 * np.median(np.abs(y - med))
        # dip depth threshold: median of lowest 0.5% points
        low = np.percentile(y, 0.8); dmax = med - low
        thr = med - 0.35 * dmax
        below = y < thr
        idx = np.where(below)[0]
        events = []
        if len(idx):
            grp = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
            for g in grp:
                if len(g) < 2: continue
                tt = t[g]; yy = y[g]
                w = med - yy
                tc = np.sum(tt * w) / np.sum(w)
                events.append((tc, float(np.sum(w)), len(g), med - yy.min()))
        # merge close events (<0.05d) 
        events.sort()
        merged = []
        for e in events:
            if merged and e[0] - merged[-1][0] < 0.05:
                continue
            merged.append(e)
        print("%-9s S%-3d tmin %.1f cad%.0f dmax %.3f sig %.4f thr %.3f events:" % (r["prov"], r["sector"], t.min(), r["texp"] * 86400, dmax, sig, thr))
        for tc, area, n, dep in merged:
            print("      tc %.3f  area(days) %.4f n=%3d maxdepth %.3f" % (tc, area, n, dep))
