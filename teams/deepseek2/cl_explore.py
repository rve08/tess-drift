"""48-ds2-a: first look at TESS folded curves of the nine leads at their Gaia P_in."""
import sys, pathlib, json
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import load_tess, primary_tess, info, ROOT

INFO = info()
for tic in ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]:
    P0 = float(INFO[tic]["P_in"])
    prim = primary_tess(tic)
    print("\n########", tic, "P_in", P0, "Tmag", INFO[tic].get("TIC_Tmag"), "Teff", INFO[tic].get("TIC_Teff"), "nprim", len(prim))
    for r in prim:
        t, y = r["t"], r["y"]
        ph = ((t - t.min()) / P0) % 1.0
        nb = 400; bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
        valid = cnt > 0
        kp = int(np.argmin(np.where(valid, mean, 9)))
        cp = (kp + 0.5) / nb
        sep = ((np.arange(nb) + 0.5) / nb - cp + 0.5) % 1.0 - 0.5
        mask_s = valid & (np.abs(sep) > 0.15) & (np.abs(sep) < 0.5)
        ks = int(np.argmin(np.where(mask_s, mean, 9)))
        cs = (ks + 0.5) / nb
        sd = 1.4826 * np.median(np.abs(y - np.median(y)))
        print("  %-9s S%-3d cad %5.0fs n=%5d t=%7.1f..%7.1f sig=%.4f  min=%.4f at ph=%.3f depth=%.4f ; 2nd min at ph=%.3f (sep %.3f) depth=%.4f" % (
            r["prov"], r["sector"], np.median(np.diff(t)) * 86400, len(t), t.min(), t.max(), sd, y.min(), cp, 1 - mean[kp], cs, (cs - cp + 0.5) % 1 - 0.5, 1 - mean[ks]))
