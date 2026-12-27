"""Independent center estimator: midpoint of the half-depth crossings of the
folded eclipse profile (no template, no single-eclipse timing).  Cross-check of
the template-centroid shift timing in planet_timing.py.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

import planet_timing as pt

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"


def halfdepth_center(t, y, P, cguess, W, nb=81):
    q = (t / P) % 1.0
    v = pt.wrap(q - cguess)
    m = np.abs(v) < W
    if m.sum() < 12:
        return None
    vv, yy = v[m], y[m]
    edges = np.linspace(-W, W, nb + 1)
    idx = np.digitize(vv, edges) - 1
    grid = 0.5 * (edges[1:] + edges[:-1])
    val = np.full(nb, np.nan)
    for k in range(nb):
        mm = idx == k
        if mm.sum() >= 2:
            val[k] = np.median(yy[mm])
    g = np.isfinite(val)
    if g.sum() < 8:
        return None
    val = np.interp(grid, grid[g], val[g])
    if nb >= 9:
        val = savgol_filter(val, min(nb // 4 * 2 + 1, 9), 2)
    base = np.median(val[np.abs(grid) > 0.75 * W])
    kmin = int(np.argmin(val))
    depth = base - val[kmin]
    if depth <= 0:
        return None
    level = base - 0.5 * depth
    # left crossing: first k in [0,kmin] with val<=level, interpolate
    left = None
    for k in range(kmin, 0, -1):
        if val[k - 1] > level >= val[k]:
            f = (val[k - 1] - level) / (val[k - 1] - val[k])
            left = grid[k - 1] + f * (grid[k] - grid[k - 1])
            break
    right = None
    for k in range(kmin, nb - 1):
        if val[k + 1] > level >= val[k]:
            f = (val[k + 1] - level) / (val[k + 1] - val[k])
            right = grid[k] + f * (grid[k + 1] - grid[k])
            break
    if left is None or right is None:
        return None
    c = 0.5 * (left + right)  # offset from cguess
    return dict(center=cguess + c, halfwidth=0.5 * (right - left), depth=depth,
                n=int(m.sum()), kmax=grid[kmin])


def measure_alt(tic, kind, ds, valid, nbin=81):
    st = pt.STARS[tic]
    P = st["P"]
    vv = valid[(valid.tic == tic) & (valid.kind == kind)]
    out = []
    for z in ds:
        sec = z["sector"]
        y = z["y"] / np.nanmedian(z["y"])
        row = vv[(vv.sector == sec)]
        for typ in ("p", "s"):
            rr = row[row.type == typ]
            if not len(rr):
                continue
            cguess = pt.STARS[tic]["c"][typ] + float(rr.iloc[0].delta)
            W = st["W"][typ]
            h = halfdepth_center(z["t"], y, P, cguess, W, nb=nbin)
            if h is None:
                continue
            out.append(dict(tic=tic, kind=kind, type=typ, sector=int(sec),
                            prov=z["prov"], phase=h["center"], halfwidth=h["halfwidth"],
                            depth=h["depth"], n=h["n"], tmid=float(np.mean(z["t"])),
                            cguess=cguess))
    return pd.DataFrame(out)


def main():
    valid = pd.read_csv(OUT / "planet_shift_valid.csv")
    valid = valid[valid.valid]
    rows = []
    for tic in pt.STARS:
        print("=====", tic, flush=True)
        for kind, ds in pt.datasets(tic):
            if kind not in ("clean", "qlp_raw", "qlp_rep"):
                continue
            r = measure_alt(tic, kind, ds, valid[valid.kind == kind])
            if len(r):
                rows.append(r)
                print(kind, len(r), flush=True)
    alt = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    alt.to_csv(OUT / "planet_alt_centres.csv", index=False)

    # gap slopes from the half-depth centres
    summary = []
    gapsall = []
    for (tic, kind), g in alt.groupby(["tic", "kind"]):
        P = pt.STARS[tic]["P"]
        gp = g[g.type == "p"].set_index("sector")
        gs = g[g.type == "s"].set_index("sector")
        common = sorted(set(gp.index) & set(gs.index))
        recs = []
        for sec in common:
            a, b = gp.loc[sec], gs.loc[sec]
            dg = ((b["phase"] - a["phase"] + 0.5) % 1.0) - 0.5
            recs.append(dict(tic=tic, kind=kind, sector=sec, tmid=a["tmid"],
                             gap_dev_sec=dg * P * 86400, dg=dg))
        rec = pd.DataFrame(recs)
        if len(rec) < 2:
            continue
        x = rec.tmid.to_numpy(float)
        y = rec.gap_dev_sec.to_numpy(float)
        # unweighted fit; half-width centres have no formal error
        A = np.c_[np.ones_like(x), x - x.mean()]
        q, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ q
        dof = len(x) - 2
        cov = np.linalg.inv(A.T @ A) * (res @ res / dof if dof > 0 else 1.0)
        summary.append(dict(tic=tic, kind=kind, n=len(rec),
                            slope_s_per_yr=q[1] * 365.25,
                            err_s_per_yr=np.sqrt(cov[1, 1]) * 365.25,
                            rms=float(np.std(res))))
        gapsall.append(rec)
    sm = pd.DataFrame(summary)
    sm.to_csv(OUT / "planet_alt_gap_summary.csv", index=False)
    print(sm.round(2).to_string(index=False))
    if gapsall:
        pd.concat(gapsall).to_csv(OUT / "planet_alt_gaps.csv", index=False)


if __name__ == "__main__":
    main()
