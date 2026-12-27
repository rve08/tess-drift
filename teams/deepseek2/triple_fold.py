"""58-ds2-a: fold on candidate inner pair periods, inspect profile and eclipse phases."""
from __future__ import annotations

import numpy as np

import triple_lib as tl

CAND = {"421256472": [1.16661, 2.33322], "270848701": [0.45427, 0.90854],
        "353151196": [1.38692, 2.775323]}

for tic, ps in CAND.items():
    print("\n=================", tic)
    rs = tl.primary(tic)
    for P in ps:
        # use all sectors, binned profile
        t = np.concatenate([r["t"] for r in rs])
        y = np.concatenate([r["y"] for r in rs])
        ph = ((t - t.min()) / P) % 1.0
        nb = 100
        bi = np.minimum((ph * nb).astype(int), nb - 1)
        prof = np.array([np.median(y[bi == i]) if (bi == i).sum() else np.nan for i in range(nb)])
        print(f"P={P:.6f}: min bin {np.nanargmin(prof)} phase {np.nanargmin(prof)/nb:.3f} "
              f"depth {1-np.nanmin(prof):.4f}; 2nd local minima:")
        # local minima
        loc = [i for i in range(nb) if prof[i] < prof[(i - 1) % nb] and prof[i] <= prof[(i + 1) % nb]
               and prof[i] < 0.995]
        for i in loc:
            print(f"   bin {i} ph {i/nb:.3f} med {prof[i]:.4f} depth {1-prof[i]:.4f}")
