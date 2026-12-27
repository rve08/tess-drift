"""58-ds2-a: print light curves around candidate extra dips (primary and alt aperture)."""
from __future__ import annotations

import numpy as np

import triple_lib as tl

CAND = [
    ("421256472", 65, 3094.6, 0.8),
    ("421256472", 101, 4103.6, 0.6),
    ("270848701", 36, 2303.5, 0.8),
    ("270848701", 63, 3014.9, 0.8),
    ("270848701", 63, 3028.2, 0.5),
    ("270848701", 63, 3033.7, 0.5),
    ("353151196", 54, 2790.2, 0.5),
    ("353151196", 81, 3526.4, 0.5),
]

for tic, sec, tc, half in CAND:
    rs = [r for r in tl.load(tic) if r["sector"] == sec]
    print(f"\n===== {tic} s{sec} around {tc} +-{half}")
    for r in rs:
        t = r["t"]
        m = (t > tc - half) & (t < tc + half)
        if m.sum() == 0:
            continue
        print(f"  -- {r['prov']} n={m.sum()} median={np.median(r['y'][m]):.4f}")
        # bin in 0.05 d bins
        edges = np.arange(tc - half, tc + half + 0.05, 0.05)
        for a, b in zip(edges[:-1], edges[1:]):
            mm = (t >= a) & (t < b)
            if mm.sum() == 0:
                continue
            y = r["y"][mm]
            ya = r["y_alt"][mm] if "y_alt" in r else np.array([np.nan])
            print(f"     {a:9.2f}-{b:9.2f} n={mm.sum():3d} y={np.median(y):.4f} "
                  f"min={y.min():.4f} alt={np.nanmedian(ya):.4f}")
