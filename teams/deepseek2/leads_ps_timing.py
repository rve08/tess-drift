"""Measure primary and secondary eclipse times separately (apsidal/turn test)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

import leads_timing as lt

TEAM = pathlib.Path(__file__).resolve().parent


def fit_window_shift(z, P, template, center, half=0.075, broad=0.02, guess=0.0):
    g, v = template
    t, y = z["t"], z["y"]
    ph = (t / P) % 1.0
    # circular distance to center
    u = ((ph - center + 0.5) % 1.0) - 0.5
    m = np.abs(u) < half
    if m.sum() < 20:
        return None
    uu = u[m]
    yy = y[m]
    def prof(delta, mask=None):
        T = np.interp((center + uu - delta) % 1.0, g, v, period=1.0)
        A = np.c_[np.ones_like(uu), uu, T]
        if mask is not None:
            A = A[mask]; Y = yy[mask]
        else:
            Y = yy
        q, *_ = np.linalg.lstsq(A, Y, rcond=None)
        return q, Y - A @ q
    grid = np.linspace(guess - broad, guess + broad, 161)
    chis = np.array([np.sum(prof(d)[1] ** 2) for d in grid])
    d0 = grid[np.argmin(chis)]; step = grid[1] - grid[0]
    r = minimize_scalar(lambda d: np.sum(prof(d)[1] ** 2),
                        bounds=(d0 - 2 * step, d0 + 2 * step), method="bounded",
                        options={"xatol": 1e-10})
    delta = r.x
    q, res = prof(delta)
    sig = 1.4826 * np.median(np.abs(res - np.median(res)))
    keep = np.abs(res) < 4 * max(sig, 1e-6)
    if keep.sum() >= 20:
        r2 = minimize_scalar(lambda d: np.sum(prof(d, keep)[1] ** 2),
                             bounds=(delta - 0.003, delta + 0.003), method="bounded",
                             options={"xatol": 1e-11})
        delta = r2.x
        q, res = prof(delta, keep)
    # error on the phase shift from the curvature of chi2(delta)
    def chi2d(d):
        return np.sum(prof(d)[1] ** 2)
    dd = 1e-4
    c0 = chi2d(delta)
    cp = chi2d(delta + dd)
    cm = chi2d(delta - dd)
    curv = (cp + cm - 2 * c0) / dd**2
    err = np.sqrt(2 / max(curv, 1e-30))
    return dict(delta=delta, err=err, amp=q[2], rms=res.std(), n=int(m.sum()))


if __name__ == "__main__":
    for tic in ("238878215", "76748236"):
        P = lt.STARS[tic]["P"]
        sectors = lt.load_sectors(tic, "QLP")
        sh = pd.read_csv(TEAM / f"lead_{tic}_QLP_shifts.csv")
        shifts = dict(zip(sh.sector, sh.delta_cycles))
        template = lt.build_template(sectors, P, shifts)
        g, v = template
        ip = int(np.argmin(v)); c1 = g[ip]; d1 = v[ip]
        # secondary: local minimum near c1+0.5
        mask = np.abs(((g - c1 - 0.5 + 0.5) % 1) - 0.5) < 0.08
        isec = np.where(mask)[0][np.argmin(v[mask])]; c2 = g[isec]; d2 = v[isec]
        print("\n=== TIC", tic, "primary phase %.4f depth %.4f; secondary %.4f depth %.4f"
              % (c1, d1, c2, d2))
        rows = []
        for z in sectors:
            rp = fit_window_shift(z, P, template, c1, guess=shifts[z["sector"]])
            rs = fit_window_shift(z, P, template, c2, guess=shifts[z["sector"]])
            if rp and rs:
                # total shifts relative to template phase coordinate
                rows.append(dict(sector=z["sector"], P_delta=rp["delta"], S_delta=rs["delta"],
                                 P_amp=rp["amp"], S_amp=rs["amp"], P_rms=rp["rms"], S_rms=rs["rms"],
                                 separation_delta=rs["delta"] - rp["delta"],
                                 separation_sec=(rs["delta"] - rp["delta"]) * P * 86400))
        r = pd.DataFrame(rows)
        print(r.round(6).to_string(index=False))
        r.to_csv(TEAM / f"lead_{tic}_ps_shifts.csv", index=False)
