"""Print full-period folded profiles for the two changing-day leads (exploration)."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info
INFO = info()
for tic in ["19492883", "455509774"]:
    P0 = float(INFO[tic]["P_in"]); prim = primary_tess(tic)
    print("\n############", tic, "P_in", P0)
    for r in prim:
        t, y = r["t"], r["y"]
        ph = ((t - t.min()) / P0) % 1.0
        nb = 80; bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
        base = np.median(mean)
        print("%-9s S%-3d cad=%4.0fs t=%.1f..%.1f  nbins80 deficit%% (bin centre phase 0..1):" % (r["prov"], r["sector"], np.median(np.diff(t)) * 86400, t.min(), t.max()))
        print("  " + " ".join("%4.1f" % ((1 - m) * 100) for m in mean))
        print("  counts: " + " ".join("%3d" % c for c in cnt))
