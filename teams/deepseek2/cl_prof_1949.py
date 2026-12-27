"""High-resolution eclipse profiles for TIC 19492883 per sector."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info
P0 = float(info()["19492883"]["P_in"])
for r in primary_tess("19492883"):
    t, y = r["t"], r["y"]; ph = ((t - t.min()) / P0) % 1.0
    nb = 400; bi = np.minimum((ph * nb).astype(int), nb - 1); cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
    valid = cnt > 0; kp = int(np.argmin(np.where(valid, mean, 9))); cp = (kp + .5) / nb
    print("\n===", r["prov"], r["sector"], "cad", np.median(np.diff(t)) * 86400, "n", len(t), "P_fold", P0, "primary min bin", cp, "depth", round(1 - mean[kp], 4))
    for tag, cc in [("P", cp), ("S", (cp + 0.64) % 1.0), ("S2", (cp - 0.64) % 1.0), ("S3", (cp+0.5)%1.0)]:
        x = ((ph - cc + 0.5) % 1.0 - 0.5) * P0 * 24
        half = 5.0
        edges = np.linspace(-half, half, 41)
        m = np.abs(x) < half; idx = np.digitize(x[m], edges) - 1
        prof = []; ns = []
        for j in range(40):
            q = idx == j
            if q.sum() >= 2:
                prof.append("%5.2f(%2d)" % ((1 - np.mean(y[m][q])) * 100, q.sum()))
            else:
                prof.append("     .    ")
        print(" %s ph=%.4f |%s|" % (tag, cc, " ".join(prof)))
