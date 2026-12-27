"""58-ds2-a: first look at the TESS light curves: per-sector stats and periodogram."""
from __future__ import annotations

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

import triple_lib as tl

for tic in ["421256472", "270848701", "353151196"]:
    print("\n=================", tic)
    for r in tl.primary(tic):
        t, y = r["t"], r["y"]
        print(f"{r['prov']:10s} s{r['sector']:3d} n={len(t):5d} t=[{t.min():.1f},{t.max():.1f}] "
              f"med={np.median(y):.4f} min={y.min():.4f} p1={np.percentile(y,1):.4f} "
              f"p99={np.percentile(y,99):.4f} std={y.std():.5f} texp={r['texp']:.4f}")
    # periodogram on the longest sector
    rs = tl.primary(tic)
    r = max(rs, key=lambda z: len(z["t"]))
    t, y = r["t"], r["y"]
    # clip out deep eclipses? no: use full
    yc = y - np.median(y)
    ls = LombScargle(t, yc)
    freq = np.linspace(1 / 20.0, 1 / 0.05, 200000)
    power = ls.power(freq)
    # top peaks
    idx = np.argsort(power)[::-1]
    seen = []
    for i in idx:
        f = freq[i]
        if all(abs(f - s) > 0.002 for s in seen):
            seen.append(f)
            print(f"  peak P={1/f:.5f} d power={power[i]:.4f}")
        if len(seen) >= 8:
            break
