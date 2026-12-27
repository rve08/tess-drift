"""One-orbit clock fits for each data type separately (job 44, question 3)."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, least_squares

from two_bodies_lib import basis_clock, load_clock, TEAM, TICS, wls


def clock_arrays(tic, label):
    if label == "TESS_g":
        t, y, s, ist, df = load_clock(tic, instrument=None)
    elif label == "TESS":
        t, y, s, ist, df = load_clock(tic, instrument="TESS")
    elif label == "g":
        t, y, s, ist, df = load_clock(tic, instrument="ASASSN", band="g")
    elif label == "V":
        t, y, s, ist, df = load_clock(tic, instrument="ASASSN", band="V")
    elif label == "all":
        t, y, s, ist, df = load_clock(tic, include_v=True)
    else:
        raise ValueError(label)
    trend = (t - np.mean(t)) / 1000.0
    return t, y, s, ist, trend, df


def fit_clock_subset(tic, label, quad=False):
    t, y, s, ist, trend, df = clock_arrays(tic, label)
    n = len(t)
    # linear and parabolic baselines
    Xline = np.column_stack([np.ones(n), trend, ist] + ([trend**2] if quad else []))
    ch_line, _, _ = wls(Xline, y, s)
    Xpar = np.column_stack([np.ones(n), trend, ist, trend**2])
    ch_par, _, _ = wls(Xpar, y, s)

    def resid(x):
        P, e, phi = np.exp(x[0]), x[1], x[2]
        X = np.column_stack([Xline, basis_clock(t, P, e, phi)])
        ch, q, rr = wls(X, y, s)
        return rr

    def obj(x):
        r = resid(x)
        return float(r @ r)

    bounds = [(np.log(20), np.log(6000)), (0, 0.9), (-2 * np.pi, 4 * np.pi)]
    de = differential_evolution(
        obj, bounds=bounds, seed=440 + (sum(map(ord, tic + label)) % 1000),
        maxiter=500, popsize=16, tol=1e-7, polish=False, updating="immediate",
        workers=1,
    )
    rr = least_squares(resid, de.x, bounds=([b[0] for b in bounds],
                                            [b[1] for b in bounds]),
                       max_nfev=1500, ftol=1e-12, xtol=1e-12, gtol=1e-12, x_scale="jac")
    P, e, phi = float(np.exp(rr.x[0])), float(rr.x[1]), float(rr.x[2])
    chi2 = float(rr.fun @ rr.fun)
    return dict(
        tic=tic, subset=label, baseline="quadratic" if quad else "linear",
        n=n, n_tess=int(ist.sum()), n_asassn=int((1 - ist).sum()),
        t_min=float(t.min()), t_max=float(t.max()), P=P, e=e, phi=phi,
        chi2_orb=chi2, chi2_line=float(ch_line), chi2_par=float(ch_par),
        dchi2_vs_line=float(ch_line - chi2), dchi2_vs_par=float(ch_par - chi2),
        red_chi2_orb=chi2 / max(1, n - 6), success=bool(rr.success),
        rms_s=float(np.sqrt(np.mean((np.asarray(rr.fun) * s) ** 2))),
    )


if __name__ == "__main__":
    rows = []
    for tic in TICS:
        for label in ["TESS_g", "TESS", "g", "V"]:
            for quad in [False, True]:
                t0 = time.time()
                r = fit_clock_subset(tic, label, quad)
                rows.append(r)
                print(tic, label, r["baseline"],
                      {k: (round(v, 3) if isinstance(v, (float, np.floating)) else v)
                       for k, v in r.items()}, "sec", round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "two_bodies_clock_subsets_all.csv", index=False)
