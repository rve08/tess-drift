"""58-ds2-a: per-sector pair template subtraction and residual dip search."""
from __future__ import annotations

import numpy as np
import pandas as pd

import triple_lib as tl

EPH = {"421256472": (1630.90650, 2.32455533),
       "270848701": (1551.81068, 0.45415990),
       "353151196": (1683.87546, 2.77532231)}  # full orbit: primary phase 0, secondary 0.488

NB = 400
rows = []
for tic in EPH:
    T0, P = EPH[tic]
    rs = tl.primary(tic)
    print("\n==========", tic, "P=", P)
    for r in rs:
        t, y = r["t"], r["y"]
        ph = ((t - T0) / P) % 1.0
        bi = np.minimum((ph * NB).astype(int), NB - 1)
        prof = np.full(NB, np.nan)
        for i in range(NB):
            m = bi == i
            if m.sum() >= 2:
                prof[i] = np.median(y[m])
        good = np.isfinite(prof)
        prof = np.interp(np.arange(NB), np.arange(NB)[good], prof[good])
        prof = np.convolve(np.r_[prof[-1], prof, prof[0]], [0.25, 0.5, 0.25], mode="valid")
        res = y / prof[bi] - 1.0
        sig = 1.4826 * np.median(np.abs(res - np.median(res)))
        r["res"] = res
        r["sig"] = sig
        # find negative clusters below -4 sigma
        m = res < -4 * sig
        tt = t[m]
        rr = res[m]
        clusters = []
        if len(tt):
            cuts = np.where(np.diff(tt) > 0.08)[0] + 1
            for g in np.split(np.arange(len(tt)), cuts):
                if len(g) < 2:
                    continue
                clusters.append((tt[g[0]], tt[g[-1]], rr[g].min(), len(g)))
        print(f"  s{r['sector']:3d} {r['prov']:10s} n={len(t):5d} sig={sig:.5f} "
              f"min={res.min():.4f} n<-4sig={m.sum():4d} clusters={len(clusters)}")
        for a, b, mn, n in clusters:
            print(f"      dip t={a:.3f}..{b:.3f} dur={b-a:.3f} min={mn:.4f} n={n}")
            rows.append(dict(tic=tic, sector=r["sector"], prov=r["prov"], t0=a, t1=b,
                             dur=b - a, min_res=mn, n=n, sig=sig))
    np.savez(tl.OUT / f"resid_{tic}.npz",
             **{f"s{r['sector']}_{r['prov']}_t": r["t"] for r in rs},
             **{f"s{r['sector']}_{r['prov']}_res": r["res"] for r in rs},
             **{f"s{r['sector']}_{r['prov']}_y": r["y"] for r in rs})

pd.DataFrame(rows).to_csv(tl.OUT / "residual_dip_clusters.csv", index=False)
print("\nsaved", len(rows), "clusters")
