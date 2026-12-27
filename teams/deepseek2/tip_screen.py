"""Fast depth/width secular-change screen for the top-60 tipping candidates."""
from __future__ import annotations

import pathlib
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.signal import savgol_filter

import tip_data as td

TEAM = pathlib.Path(__file__).resolve().parent
warnings.filterwarnings("ignore")


def circ(u):
    return ((u + 0.5) % 1.0) - 0.5


def make_template(T, Y, P, T0, c, W):
    ph = (T / P - T0 / P - c) % 1.0
    u = circ(ph)
    m = np.abs(u) < W
    uu, yy = u[m], Y[m]
    if len(uu) < 60:
        return None
    nb = 80
    edges = np.linspace(-W, W, nb + 1)
    idx = np.minimum(np.digitize(uu, edges) - 1, nb - 1)
    grid = 0.5 * (edges[:-1] + edges[1:])
    vals = np.array([np.median(yy[idx == k]) if (idx == k).sum() > 2 else np.nan
                     for k in range(nb)])
    ok = np.isfinite(vals)
    if ok.sum() < 10:
        return None
    vals = np.interp(grid, grid[ok], vals[ok])
    # baseline from edges
    edge = np.r_[vals[:6], vals[-6:]]
    base = float(np.median(edge))
    depth = base - float(np.min(vals))
    if depth < 0.001:
        return None
    vals = savgol_filter(vals, 7, 3, mode="interp")
    tpl = (vals - base) / depth          # 0 outside, -1 at deepest
    # half depth crossing on each side
    half = np.where(tpl < -0.5)[0]
    if len(half) < 2:
        return None
    halfwidth = (half[-1] - half[0] + 1) * (grid[1] - grid[0]) / 2
    return grid, tpl, depth, base, max(halfwidth, grid[1] - grid[0])


def fit_sector(t, y, P, T0, c, W, grid, tpl, depth0, base0, hw0):
    ph = (t / P - T0 / P - c) % 1.0
    u = circ(ph)
    m = np.abs(u) < W
    uu, yy = u[m], y[m]
    if len(uu) < 25:
        return None
    depth0 = max(depth0, 1e-4)
    hw0 = max(hw0, 0.002)

    def res(q):
        sh, ls, amp, b0, b1 = q
        s = np.exp(ls)
        x = (uu - sh) / s
        F = np.interp(x, grid, tpl, left=0.0, right=0.0)
        return (yy - (b0 + b1 * uu + amp * F))

    x0 = [0.0, 0.0, depth0, base0, 0.0]
    lb = [-0.12, -0.8, 0.05 * depth0, 0.5, -1.0]
    ub = [0.12, 0.8, 20.0 * depth0, 1.5, 1.0]
    try:
        rr = least_squares(res, x0, bounds=(lb, ub), loss="soft_l1", f_scale=0.004,
                           x_scale=[0.005, 0.05, depth0, 0.01, 0.01], max_nfev=300)
    except Exception:
        return None
    j = rr.jac
    try:
        cov = np.linalg.inv(j.T @ j) * np.sum(rr.fun ** 2) / max(1, len(yy) - 5)
    except Exception:
        return None
    q = rr.x
    return dict(shift=q[0], logw=q[1], width=np.exp(q[1]),
                depth=q[2], depth_err=np.sqrt(max(cov[2, 2], 1e-30)),
                logw_err=np.sqrt(max(cov[1, 1], 1e-30)),
                depth0=depth0, base=q[3], n=len(yy),
                rms=float(np.std(rr.fun)))


def find_two_minima(prof, sep=0.12):
    # prof 300 bins over 0..1
    nb = len(prof)
    imin = int(np.nanargmin(prof))
    valid = [k for k in range(nb)
             if min(abs(k - imin), nb - abs(k - imin)) / nb > sep
             and np.isfinite(prof[k])]
    second = min(valid, key=lambda k: prof[k]) if valid else None
    if second is not None and prof[second] > 0.995:
        second = None
    return imin, second


def screen_one(row):
    tic = str(row["tic"])
    secs = td.load(tic)
    if len(secs) < 3:
        return None
    T = np.concatenate([z["t"] for z in secs])
    Y = np.concatenate([z["y"] for z in secs])
    P, T0 = float(row["pair_period_d"]), float(row["main_eclipse_btjd"])
    nb = 300
    ph = ((T - T0) / P) % 1.0
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.array([np.median(Y[idx == k]) if (idx == k).sum() > 2 else np.nan for k in range(nb)])
    if np.sum(np.isfinite(prof)) < 50:
        return None
    # fill circular nan
    for k in range(nb):
        if not np.isfinite(prof[k]):
            prof[k] = np.nanmedian(prof)
    i1, i2 = find_two_minima(prof, sep=0.13)
    candidates = [(i1, prof[i1])]
    if i2 is not None:
        candidates.append((i2, prof[i2]))
    cand = []
    for k, val in candidates:
        c = (k + 0.5) / nb
        # duration table is in days; choose half-window phase
        dur = float(row.get("dur1_d" if c == (i1 + 0.5) / nb else "dur2_d", 0.15))
        W = min(0.24, max(0.055, 1.1 * dur / P))
        tpl = make_template(T, Y, P, T0, c, W)
        if tpl is None:
            continue
        grid, tv, depth0, base0, hw0 = tpl
        fits = []
        for z in secs:
            r = fit_sector(z["t"], z["y"], P, T0, c, W, grid, tv, depth0, base0, hw0)
            if r is not None:
                r.update(sector=z["sector"], tmid=float(np.median(z["t"])),
                         prov=z["provenance"], cadence=z["cadence"])
                fits.append(r)
        if len(fits) >= 3:
            cand.append(dict(c=c, W=W, depth0=depth0, hw0=hw0, fits=fits,
                             global_min=float(prof[k])))
    return dict(tic=tic, P=P, T0=T0, secs=len(secs), candidates=cand,
                ra=float(row["ra"]), dec=float(row["dec"]),
                prov=row["provenance"], lap=float(row["lap_d"]),
                e=float(row["e"]), G=float(row["G"]), Tproxy=float(row["Tproxy"]),
                index=int(row["index"]))


if __name__ == "__main__":
    sel = pd.read_csv(TEAM / "tip_selected.csv")
    out = []
    for i, row in sel.iterrows():
        try:
            r = screen_one(row)
        except Exception as e:
            print("ERR", row["tic"], repr(e)[:120], flush=True)
            continue
        if r is not None:
            out.append(r)
        print(i, row["tic"], row["provenance"], "sectors", len(td.load(str(row["tic"]))) if False else "",
              "cand", len(r["candidates"]) if r else 0, flush=True)
    __import__("json").dump(out, open(TEAM / "tip_screen_raw.json", "w"), indent=1)
