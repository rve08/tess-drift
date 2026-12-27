"""62-ds-a: subtract the inner-pair folded template and list third-star dip residuals."""
from __future__ import annotations

import numpy as np
import pandas as pd

import dm_sge_fold as F

TEAM, OUT = F.TEAM, F.OUT
SECTORS = F.SECTORS
P, T0 = 2.77532231, 1683.87546


def template_resid(t, y, P=P, T0=T0, nb=400):
    ph = ((t - T0) / P) % 1.0
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    for i in range(nb):
        m = bi == i
        if m.sum() >= 2:
            prof[i] = np.median(y[m])
    good = np.isfinite(prof)
    prof = np.interp(np.arange(nb), np.arange(nb)[good], prof[good])
    # light smoothing only on the out-of-eclipse part is unnecessary; 400 bins ~10 min
    return y - prof[bi], prof[bi], bi


def clusters(t, res, sig, thr, gap=0.15, minpts=2):
    m = res < -thr * sig
    tt = t[m]
    if not len(tt):
        return []
    cuts = np.where(np.diff(tt) > gap)[0] + 1
    rows = []
    for g in np.split(np.arange(len(tt)), cuts):
        if len(g) < minpts:
            continue
        rows.append(dict(t0=tt[g[0]], t1=tt[g[-1]], tmid=0.5 * (tt[g[0]] + tt[g[-1]]),
                         dur=tt[g[-1]] - tt[g[0]], n=len(g), depth=float(-res[m][g].min()),
                         mean_depth=float(-res[m][g].mean())))
    return rows


if __name__ == "__main__":
    allrows = []
    for ap in ["f2", "f1"]:
        for sec in SECTORS:
            for mask in ["02048", "0"]:
                t, y = F.load_own(sec, ap, mask)
                res, prof, bi = template_resid(t, y)
                # out-of-eclipse residual sigma
                ph = ((t - T0) / P) % 1.0
                oot = ((ph > 0.2) & (ph < 0.3)) | ((ph > 0.7) & (ph < 0.8))
                sig = 1.4826 * np.median(np.abs(res[oot] - np.median(res[oot])))
                rows = clusters(t, res, sig, 5.0, gap=0.12, minpts=2)
                for r in rows:
                    r.update(sec=sec, ap=ap, mask=mask, sig=sig)
                allrows += rows
                print(f"s{sec} {ap} mask{mask}: n={len(t)} sig={sig:.5f} clusters={len(rows)}")
                if sec in (54, 81) and rows:
                    for r in rows:
                        if r["depth"] > 0.008:
                            print("   t=%.3f-%.3f dur %.3f depth %.4f mean %.4f n=%d" %
                                  (r["t0"], r["t1"], r["dur"], r["depth"], r["mean_depth"], r["n"]))
                np.savez(OUT / f"resid_s{sec:04d}_{ap}_{mask}.npz", t=t, res=res, prof=prof, sig=sig)
    df = pd.DataFrame(allrows)
    df.to_csv(TEAM / "dm_sge_residual_clusters_raw.csv", index=False)
    print("total clusters", len(df))
