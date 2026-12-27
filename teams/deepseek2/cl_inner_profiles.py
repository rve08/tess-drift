import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info
INFO = info()
for tic in ["242294505", "66033395", "48207256", "80379953"]:
    P0 = float(INFO[tic]["P_in"]); print("\n########", tic, "P_in", P0)
    for r in primary_tess(tic):
        t, y = r["t"], r["y"]; ph = ((t - t.min()) / P0) % 1.0; nb = 80
        bi = np.minimum((ph * nb).astype(int), nb - 1); cnt = np.bincount(bi, minlength=nb)
        med = np.array([np.median(y[bi == k]) if cnt[k] > 0 else np.nan for k in range(nb)])
        base = np.nanmedian(med)
        print("  S%-3d %-9s cad%4.0f n=%5d med OOT %.4f | deficit%% by bin 0..79: %s" % (r["sector"], r["prov"], r["texp"] * 86400, len(t), base, " ".join("  .  " if not np.isfinite(m) else "%5.2f" % ((1 - m / base) * 100) for m in med)))
