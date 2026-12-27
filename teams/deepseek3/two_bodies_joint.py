"""Joint one-/two-orbit fits to speeds, eclipse clock and astrometry (job 44)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, least_squares

from two_bodies_lib import (
    TICS, TREF, TEAM, astro_null, basis_astro, basis_clock, basis_rv,
    inner_cols, load_astrometry, load_clock, load_rv, wls,
)

CACHE = TEAM / "cache" / "new_hidden"


def load_all():
    speed = pd.read_csv(TEAM / "new_hidden_speeds.csv", dtype={"tic": str}).set_index("tic")
    data = {}
    for tic in TICS:
        tc, yc, sc, ist, clock_df = load_clock(tic, instrument=None)
        tr, vr, sr = load_rv(tic)
        Va, skipped = load_astrometry(tic)
        K = int(speed.loc[tic, "K_inner"])
        data[tic] = dict(
            tc=tc, yc=yc, sc=sc, ist=ist, trend=(tc - np.mean(tc)) / 1000.0,
            tr=tr, vr=vr, sr=sr,
            K=K, Xinner=inner_cols(tr, tic, K), _tic=tic,
            ta=Va.t.to_numpy(), wa=Va.w.to_numpy(), sa=Va.sig.to_numpy(),
            psia=Va.psi.to_numpy(), pfa=Va.pf.to_numpy(), astro_table=Va,
        )
    return data


def design_clock(data, x, quad_clock=False):
    cols = [np.ones(len(data["tc"])), data["trend"], data["ist"]]
    if quad_clock:
        cols.append(data["trend"] ** 2)
    for j in range(len(x) // 3):
        P, e, phi = np.exp(x[3 * j]), x[3 * j + 1], x[3 * j + 2]
        cols.extend(basis_clock(data["tc"], P, e, phi).T)
    return np.column_stack(cols)


def design_rv(data, x):
    cols = np.column_stack([np.ones(len(data["tr"])), data["Xinner"]])
    for j in range(len(x) // 3):
        P, e, phi = np.exp(x[3 * j]), x[3 * j + 1], x[3 * j + 2]
        cols = np.column_stack([cols, basis_rv(data["tr"], P, e, phi)])
    return cols


def design_astro(data, x):
    cols = astro_null(data["ta"], data["psia"], data["pfa"])
    for j in range(len(x) // 3):
        P, e, phi = np.exp(x[3 * j]), x[3 * j + 1], x[3 * j + 2]
        cols = np.column_stack([cols, basis_astro(data["ta"], data["psia"], P, e, phi)])
    return cols


def profile(data, x, scales=(1.0, 1.0, 1.0), quad_clock=False):
    """Return total chi2 and whitened residuals for a common set of orbits."""
    ch_c, _, rc = wls(design_clock(data, x, quad_clock), data["yc"], data["sc"] * scales[0])
    ch_r, _, rr = wls(design_rv(data, x), data["vr"], data["sr"] * scales[1])
    ch_a, _, ra = wls(design_astro(data, x), data["wa"], data["sa"] * scales[2])
    return float(ch_c + ch_r + ch_a), np.concatenate([rc, rr, ra]), (ch_c, ch_r, ch_a)


def predictions(data, x, scales=(1.0, 1.0, 1.0), quad_clock=False):
    """Fitted model values for the three data streams (profiled linear terms)."""
    Xc = design_clock(data, x, quad_clock)
    _, qc, _ = wls(Xc, data["yc"], data["sc"] * scales[0])
    Xr = design_rv(data, x)
    _, qr, _ = wls(Xr, data["vr"], data["sr"] * scales[1])
    Xa = design_astro(data, x)
    _, qa, _ = wls(Xa, data["wa"], data["sa"] * scales[2])
    return Xc @ qc, Xr @ qr, Xa @ qa


def fit_one(data, seed=44001, maxiter=500, popsize=18, starts=None, bounds=None,
            scales=(1.0, 1.0, 1.0), quad_clock=False):
    """Global one-orbit joint fit with profile-linear nuisance terms."""
    if bounds is None:
        bounds = [(np.log(20.0), np.log(6000.0)), (0.0, 0.9), (-2 * np.pi, 4 * np.pi)]
    b_lo, b_hi = np.array(bounds, float).T
    if starts:
        best = None
        for x0 in starts:
            rr = least_squares(lambda x: profile(data, x, scales, quad_clock)[1], x0, bounds=(b_lo, b_hi),
                               max_nfev=1200, ftol=1e-12, xtol=1e-12, gtol=1e-12, x_scale="jac")
            if best is None or rr.fun @ rr.fun < best[0]:
                best = (float(rr.fun @ rr.fun), rr.x, rr)
        return best[1], best[0], best[2]
    res = differential_evolution(
        lambda x: profile(data, x, scales, quad_clock)[0], bounds=bounds, seed=seed,
        maxiter=maxiter, popsize=popsize, tol=1e-7, polish=False,
        updating="immediate", workers=1,
    )
    rr = least_squares(lambda x: profile(data, x, scales, quad_clock)[1], res.x, bounds=(b_lo, b_hi),
                       max_nfev=1200, ftol=1e-12, xtol=1e-12, gtol=1e-12, x_scale="jac")
    return rr.x, float(rr.fun @ rr.fun), rr


def fit_two_from(data, x0, bounds=None, max_nfev=2000, scales=(1.0, 1.0, 1.0),
                 quad_clock=False):
    if bounds is None:
        bounds = (
            [np.log(20.0), 0.0, -2 * np.pi] * 2,
            [np.log(6000.0), 0.9, 4 * np.pi] * 2,
        )
    lo, hi = bounds
    x0 = np.asarray(x0, float)
    x0 = np.minimum(np.maximum(x0, np.asarray(lo) + 1e-9), np.asarray(hi) - 1e-9)
    rr = least_squares(lambda x: profile(data, x, scales, quad_clock)[1], x0, bounds=(lo, hi),
                       max_nfev=max_nfev, ftol=1e-12, xtol=1e-12, gtol=1e-12, x_scale="jac")
    return rr.x, float(rr.fun @ rr.fun), rr


def sort_orbits(x):
    if len(x) == 6 and x[0] > x[3]:
        return np.r_[x[3:6], x[0:3]]
    return x


def parameters(x):
    return [dict(P=float(np.exp(x[3 * j])), e=float(x[3 * j + 1]),
                 phi=float(x[3 * j + 2])) for j in range(len(x) // 3)]


if __name__ == "__main__":
    data = load_all()
    print("loaded", {k: (len(v["tc"]), len(v["tr"]), len(v["ta"])) for k, v in data.items()})
