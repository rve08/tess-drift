"""Quick look: raw TESS light curves folded at the seven claimed second-rhythm periods."""
import pathlib, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT
INFO = info()
SEVEN = ["356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
for tic in SEVEN:
    p2 = float(INFO[tic]["second_period"]) if "second_period" in INFO[tic] else None
    r = INFO[tic]
    print("\n########", tic, "P_in", r["P_in"], "P2", p2)
    prim = primary_tess(tic)
    t = np.concatenate([x["t"] for x in prim]); y = np.concatenate([x["y"] for x in prim])
    sig = 1.4826 * np.median(np.abs(y - np.median(y)))
    for nb in [20]:
        ph = ((t - t.min()) / p2) % 1.0
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb)
        mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
        sd = sig / np.sqrt(np.maximum(cnt, 1))
        z = (1 - mean) / sd
        print("  nb=%d raw bins: " % nb)
        print("    deficit%%: " + " ".join("%6.2f" % ((1 - m) * 100) for m in mean))
        print("    z:        " + " ".join("%6.1f" % q for q in z))
        print("    n:        " + " ".join("%6d" % q for q in cnt))
        k = int(np.argmax(z))
        print("    best 0.05-phase bin idx %d (phase %.3f) deficit %.3f%% z=%.1f" % (k, (k + 0.5) / nb, (1 - mean[k]) * 100, z[k]))
    # per-sector amplitude at P2 phase bins max depth
    for x in prim:
        ts, ys = x["t"], x["y"]; ph = ((ts - t.min()) / p2) % 1.0; nb = 20
        bi = np.minimum((ph * nb).astype(int), nb - 1); cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=ys, minlength=nb) / np.maximum(cnt, 1)
        sd = 1.4826 * np.median(np.abs(ys - np.median(ys))) / np.sqrt(np.maximum(cnt, 1)); z = (1 - mean) / sd
        k = int(np.argmax(z))
        print("     S%-3d %-9s cad%4.0f best bin z%.1f at ph%.3f deficit%.2f%%  (raw dip max depth %.1f%%)" % (x["sector"], x["prov"], np.median(np.diff(ts)) * 86400, z[k], (k + .5) / nb, (1 - mean[k]) * 100, (1 - ys.min()) * 100))
