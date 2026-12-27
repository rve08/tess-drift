"""Four-lap timing, second pass: aligned templates, no linear window baseline."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.signal import savgol_filter

import four_data as fd
from four_timing import SPEC, W, WM, NBIN, circ_dist

TEAM = pathlib.Path(__file__).resolve().parent


def build_template(secs, P, c, Pother, cother, shifts):
    us, ys = [], []
    for z in secs:
        ph = (z["t"] / P - shifts.get(z["sector"], 0.0)) % 1.0
        u = ((ph - c + 0.5) % 1.0) - 0.5
        m = np.abs(u) < W
        pho = (z["t"] / Pother) % 1.0
        for co in cother:
            m &= circ_dist(pho, co) > WM
        us.append(u[m])
        ys.append(z["y"][m] - 1.0)
    u = np.concatenate(us)
    y = np.concatenate(ys)
    edges = np.linspace(-W, W, NBIN + 1)
    idx = np.minimum(np.digitize(u, edges) - 1, NBIN - 1)
    grid = 0.5 * (edges[:-1] + edges[1:])
    vals = np.array([np.median(y[idx == k]) if (idx == k).sum() > 3 else np.nan
                     for k in range(NBIN)])
    ok = np.isfinite(vals)
    vals = np.interp(grid, grid[ok], vals[ok])
    vals = savgol_filter(vals, 7, 3, mode="interp")
    vals -= np.median(vals)
    return grid, vals


def fit_shift(z, P, grid, vals, c, Pother, cother, prev_shift):
    ph = (z["t"] / P - prev_shift) % 1.0
    u = ((ph - c + 0.5) % 1.0) - 0.5
    m = np.abs(u) < W
    pho = (z["t"] / Pother) % 1.0
    for co in cother:
        m &= circ_dist(pho, co) > WM
    uu = u[m]
    yy = z["y"][m] - 1.0
    if len(uu) < 15:
        return None

    def prof(d):
        T = np.interp(uu - d, grid, vals)
        A = np.c_[np.ones_like(uu), T]
        q, *_ = np.linalg.lstsq(A, yy, rcond=None)
        return q, yy - A @ q

    ds = np.linspace(-0.035, 0.035, 141)
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in ds])
    d0 = ds[np.argmin(chis)]
    step = ds[1] - ds[0]
    res = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                          bounds=(d0 - 2 * step, d0 + 2 * step),
                          method="bounded", options={"xatol": 1e-11})
    delta = res.x
    q, r = prof(delta)
    rms = r.std()
    dd = 0.001
    c0 = np.sum(r ** 2)
    cp = np.sum(prof(delta + dd)[1] ** 2)
    cm = np.sum(prof(delta - dd)[1] ** 2)
    curv = (cp + cm - 2 * c0) / dd**2
    err = rms * np.sqrt(2 / max(curv, 1e-30))
    return dict(delta=delta, err=err, amp=q[1], rms=rms, n=len(uu))


def run_one(tic, niter=2):
    sp = SPEC[tic]
    secs = fd.load(tic)
    print("\n================ TIC", tic)
    out = {}
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        PO = sp["PB" if lab == "A" else "PA"]
        co = sp["cB" if lab == "A" else "cA"]
        for typ, c in zip(("p", "s"), cs):
            shifts = {z["sector"]: 0.0 for z in secs}
            for it in range(niter):
                grid, vals = build_template(secs, P, c, PO, co, shifts)
                newshifts, rows = {}, []
                for z in secs:
                    r = fit_shift(z, P, grid, vals, c, PO, co, shifts[z["sector"]])
                    if r is None:
                        newshifts[z["sector"]] = shifts[z["sector"]]
                        continue
                    total = shifts[z["sector"]] + r["delta"]
                    newshifts[z["sector"]] = total
                    rows.append(dict(sector=z["sector"], delta=total, new_delta=r["delta"],
                                     err=r["err"], rms=r["rms"], amp=r["amp"], n=r["n"],
                                     tmid=float(np.median(z["t"])),
                                     prev_shift=shifts[z["sector"]]))
                shifts = newshifts
                print(" ", lab, typ, "iter", it,
                      [(q["sector"], round(q["delta"], 6), round(q["err"], 6),
                        round(q["amp"], 3), q["n"]) for q in rows])
            out[(lab, typ)] = rows
    return secs, out


def combine(tic, secs, out):
    sp = SPEC[tic]
    allrows = []
    for lab in ("A", "B"):
        P = sp["P" + lab]
        cs = sp["c" + lab]
        pdct = {q["sector"]: q for q in out[(lab, "p")]}
        sdct = {q["sector"]: q for q in out[(lab, "s")]}
        for sec in sorted(set(pdct) & set(sdct)):
            rp, rs = pdct[sec], sdct[sec]
            nrep = int(round(rp["tmid"] / P - cs[0] - rp["delta"]))
            tp = (nrep + cs[0] + rp["delta"]) * P
            ts = (nrep + cs[1] + rs["delta"]) * P
            allrows.append(dict(pair=lab, sector=sec, nrep=nrep, t_p=tp, t_s=ts,
                                p_delta=rp["delta"], s_delta=rs["delta"],
                                p_err=rp["err"], s_err=rs["err"],
                                p_rms=rp["rms"], s_rms=rs["rms"],
                                p_amp=rp["amp"], s_amp=rs["amp"],
                                p_n=rp["n"], s_n=rs["n"]))
    return pd.DataFrame(allrows)


if __name__ == "__main__":
    for tic in SPEC:
        secs, out = run_one(tic)
        r = combine(tic, secs, out)
        r.to_csv(TEAM / f"four2_{tic}_times.csv", index=False)
        for lab in ("A", "B"):
            d = r[r.pair == lab]
            if len(d):
                print("\n  ", lab, "\n", d[["sector", "nrep", "p_delta", "s_delta",
                                             "p_err", "s_err", "p_amp", "s_amp",
                                             "p_rms", "s_rms"]].round(6).to_string(index=False))
