import sys, pathlib
import numpy as np
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess, primary_tess, ROOT

for tic, P0 in [("349202681", 9.04), ("453535118", 3.48)]:
    print("############", tic, "P0", P0)
    allr = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=True)
    for r in allr:
        y = r["y"]; t = r["t"]
        print("  %-9s S%-3d cad %5.0f s n=%5d  t %.1f..%.1f  med %.4f  min %.4f  p1 %.4f p99 %.4f  sigma(mad) %.4f" % (
            r["prov"], r["sector"], np.median(np.diff(t)) * 86400, len(t), t.min(), t.max(), np.median(y), y.min(),
            np.percentile(y, 1), np.percentile(y, 99), 1.4826 * np.median(np.abs(y - np.median(y)))))
        ph = ((t - t.min()) / P0) % 1.0
        nb = 400
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb)
        s = np.bincount(bi, weights=y, minlength=nb)
        mean = np.where(cnt > 0, s / np.maximum(cnt, 1), np.nan)
        # deepest bins
        order = np.argsort(mean)
        picks = []
        for k in order:
            if not np.isfinite(mean[k]):
                continue
            if all(min(abs(k - p), nb - abs(k - p)) > nb * 0.06 for p in picks):
                picks.append(k)
            if len(picks) >= 5:
                break
        print("     nominal-fold dips:", ", ".join("ph=%.3f d=%.4f n=%d" % ((k + 0.5) / nb, 1 - mean[k], cnt[k]) for k in picks))
    # combined primary fold, fine bin around min
    prim = primary_tess(tic)
    tcat = np.concatenate([r["t"] for r in prim]); ycat = np.concatenate([r["y"] for r in prim])
    ph = ((tcat - tcat.min()) / P0) % 1.0
    nb = 500
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=ycat, minlength=nb) / np.maximum(cnt, 1)
    order = np.argsort(mean); picks = []
    for k in order:
        if all(min(abs(k - p), nb - abs(k - p)) > nb * 0.06 for p in picks):
            picks.append(k)
        if len(picks) >= 4:
            break
    print("  COMBINED PRIMARY-FOLD:", ", ".join("ph=%.4f d=%.4f n=%d" % ((k + 0.5) / nb, 1 - mean[k], cnt[k]) for k in picks))
