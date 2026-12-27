"""Print folded eclipse profiles around the primary of each sector (exploration)."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess, primary_tess

for tic, P0 in [("349202681", 9.04), ("453535118", 3.48)]:
    print("\n############", tic)
    allr = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False)
    for r in sorted(allr, key=lambda z: (z["prov"], z["sector"])):
        t, y = r["t"], r["y"]
        ph = ((t - t.min()) / P0) % 1.0
        nb = 400
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb)
        mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
        k0 = int(np.argmin(np.where(cnt > 0, mean, 9)))
        c = (k0 + 0.5) / nb
        # adjacent dip: local min nearest c+0.5
        k1 = int(np.argmin(np.abs(((np.arange(nb) + 0.5) / nb - c - 0.5 + 0.5) % 1 - 0.5)))
        c2 = (k1 + 0.5) / nb
        for tag, cc in [("P", c), ("S", c2)]:
            x = ((ph - cc + 0.5) % 1.0 - 0.5) * P0 * 24  # hours from centre
            m = np.abs(x) < 5.0
            edges = np.linspace(-5, 5, 41)
            idx = np.digitize(x[m], edges) - 1
            prof = []
            for j in range(40):
                q = idx == j
                if q.sum() > 0:
                    prof.append((1 - np.mean(y[m][q])) * 100)
                else:
                    prof.append(np.nan)
            s = " ".join("  . " if not np.isfinite(v) else "%5.2f" % v for v in prof)
            print("%-9s S%-3d %s c=%.4f |%s|" % (r["prov"], r["sector"], tag, cc, s))
