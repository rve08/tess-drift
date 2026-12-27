"""62-ds-a: first look at own photometry, inner ephemeris and folded light."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
SECTORS = [14, 40, 54, 80, 81]
P0, T00 = 2.77532231, 1683.87546


def load(sec, ap="f2", mask="02048"):
    d = np.load(OUT / f"phot_s{sec:04d}.npz")
    t, f, q = d["t"], d[ap], d["q"]
    if mask == "02048":
        m = np.isin(q, [0, 2048]) & (f > 0)
    elif mask == "0":
        m = (q == 0) & (f > 0)
    else:
        m = np.isfinite(t) & (f > 0)
    t, f = t[m], f[m]
    base = np.percentile(f, 85)
    return t, f / base


def find_eclipses(t, y, P=P0, T0=T00, halfwin=0.14, depth_min=0.2):
    """Primary/secondary minimum per predicted cycle: time of minimum flux near T0+nP/2."""
    out = []
    n0 = int(np.floor((t.min() - T0) / (P / 2)))
    n1 = int(np.ceil((t.max() - T0) / (P / 2)))
    for n in range(n0, n1 + 1):
        tc = T0 + n * P / 2
        m = (t > tc - halfwin) & (t < tc + halfwin)
        if m.sum() < 4:
            continue
        tt, yy = t[m], y[m]
        if yy.min() > 1 - depth_min:
            continue
        # center of points below 1-depth_min/2, or parabola on lowest points
        mm = yy < 1 - depth_min / 2
        if mm.sum() < 2:
            continue
        # flux-weighted dip centroid
        w = 1 - yy[mm]
        cen = np.sum(tt[mm] * w) / np.sum(w)
        out.append(dict(kind=int(n % 2), n=n, tc=tc, center=cen, npts=int(mm.sum()),
                        tmin=tt[np.argmin(yy)], depth=1 - yy.min(), t0=tt.min(), t1=tt.max()))
    return pd.DataFrame(out)


if __name__ == "__main__":
    allrows = []
    for sec in SECTORS:
        t, y = load(sec, "f2")
        e = find_eclipses(t, y)
        e["sector"] = sec
        print(f"\n=== s{sec} n={len(t)} baseline~{np.percentile(y,85):.3f} eclipses={len(e)}")
        print(e[["kind", "n", "center", "npts", "depth"]].to_string(index=False))
        allrows.append(e)
    e = pd.concat(allrows)
    e.to_csv(TEAM / "dm_sge_eclipses_rough.csv", index=False)
    for kind in (0, 1):
        z = e[e.kind == kind].sort_values("n")
        if len(z) > 2:
            c = np.polyfit(z.n, z.center, 1)
            res = z.center - np.polyval(c, z.n)
            print(f"kind {kind}: n={len(z)} P={c[0]:.8f} T0={c[1]:.6f} rms={res.std()*1440:.1f} min")
