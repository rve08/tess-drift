"""500 fake sets (permuted standardised residuals, same scatter) for the joint fit,
plus the per-year eclipse-delay forecasts.

Rule: teams/deepseek/rule_four_hidden.md
"""
from __future__ import annotations
import copy
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import four_hidden_lib as L
import four_hidden_explore as E
import four_hidden_analyze as A

YEAR_DATES = {}
try:
    from astropy.time import Time
    for y in (2027, 2028, 2030):
        jd0 = Time(f"{y}-01-01T00:00:00", scale="tdb").jd
        jd1 = Time(f"{y+1}-01-01T00:00:00", scale="tdb").jd
        jdmid = Time(f"{y}-07-01T00:00:00", scale="tdb").jd
        YEAR_DATES[y] = (jd0 - 2457000.0, jdmid - 2457000.0, jd1 - 2457000.0)
except Exception as ex:  # fallback: July 1 is day 181 of a non-leap year
    print("astropy unavailable", ex)
    for y in (2027, 2028, 2030):
        base = 4830.0 + (y - 2027) * 365.25
        YEAR_DATES[y] = (base, base + 181.0, base + 365.25)


def model_predictions(x, D, parts):
    P = np.exp(x[0]); e = x[1]; Tp = x[2]; om = x[3]; inc = x[4]; node = x[5]
    a12 = x[6]; S = x[7]; plx = x[8]
    K_del = parts["K_del"]
    dshape = L.delay_shape(D.tc, P, e, Tp, om)
    clock_model = D.Dc @ parts["coc"] + K_del * dshape
    vorb = K_del * L.C_KMS * L.velocity_shape(D.tv, P, e, Tp, om)
    Xv = np.column_stack([D.Dv, vorb])
    rv_model = Xv @ parts["cov"]
    usky = L.sky_unit(D.ta, P, e, Tp, om, inc, node, D.psi)
    aorb = plx * a12 * (1.0 - S - D.dn * S) * usky
    astro_model = plx * D.pf + D.Da @ parts["coa"] + aorb
    return clock_model, rv_model, astro_model


def apply_model(x, D, parts):
    return model_predictions(x, D, parts)


def refit(D, x0, max_nfev=160):
    lo = np.array([np.log(300.0), 0.0, x0[2] - 900.0, -2 * np.pi, 0.03, -2 * np.pi, 0.05, -6.0, 0.05])
    hi = np.array([np.log(9000.0), 0.95, x0[2] + 900.0, 4 * np.pi, np.pi - 0.03, 4 * np.pi, 100.0, 6.0, 60.0])
    xx0 = np.clip(x0, lo + 1e-6, hi - 1e-6)

    def fun(x):
        r = L.chi2_theta(x, D)
        if np.isscalar(r):
            return np.full(len(D.tc) + len(D.tv) + len(D.ta), 1e5)
        return r
    sol = least_squares(fun, xx0, bounds=(lo, hi), max_nfev=max_nfev, xtol=1e-11, ftol=1e-11, x_scale="jac")
    return sol, L.chi2_theta(sol.x, D, want_parts=True)


def delay_at(t, x, parts):
    """Predicted O-C delay (seconds, + late) relative to the linear clock baseline,
    in the g band and outside TESS (indicators 0)."""
    P = np.exp(x[0]); e = x[1]; Tp = x[2]; om = x[3]
    a12 = x[6]
    return a12 * L.AU_LIGHT_S * np.sin(x[4]) * L.delay_shape(np.atleast_1d(t), P, e, Tp, om)


def forecasts(x, parts):
    out = {}
    for y, (t0, tm, t1) in YEAR_DATES.items():
        tt = np.linspace(t0, t1, 400)
        z = delay_at(tt, x, parts)
        out[f"oc_{y}_mid_s"] = float(delay_at(tm, x, parts)[0])
        out[f"oc_{y}_min_s"] = float(z.min())
        out[f"oc_{y}_max_s"] = float(z.max())
        out[f"oc_{y}_year_start_s"] = float(z[0])
        out[f"oc_{y}_year_end_s"] = float(z[-1])
    return out


def fake_once(D, x_real, parts_real, rng):
    # model and standardised residuals at the real fit
    cm, vm, am = model_predictions(x_real, D, parts_real)
    rc = (D.yc - cm) / D.sc
    rv = (D.yv - vm) / D.sv
    ra = (D.ya - am) / D.sa
    Df = copy.copy(D)
    Df.yc = cm + D.sc * rng.permutation(rc)
    Df.yv = vm + D.sv * rng.permutation(rv)
    Df.ya = am + D.sa * rng.permutation(ra)
    sol, parts = refit(Df, x_real)
    return sol, parts, Df


def run(tic, n_fake=500, seed=20261225, verbose=True):
    D, allres = E.run_star(tic, verbose=False)
    xr = A.canonicalize_theta(allres[0][6])
    parts_r = L.chi2_theta(xr, D, want_parts=True)
    dr = A.derive(xr, D, parts_r)
    fc = forecasts(xr, parts_r)
    print(f"=== {tic} real chi2 {parts_r['chi2']:.2f} P {dr['P']:.1f} e {dr['e']:.3f}", flush=True)
    rng = np.random.default_rng(seed + int(tic))
    rows = []
    t0 = time.time()
    stat_x = []
    for k in range(n_fake):
        try:
            sol, parts, Df = fake_once(D, xr, parts_r, rng)
            x = A.canonicalize_theta(sol.x)
            d = A.derive(x, D, parts)
            f = forecasts(x, parts)
            d.update(f)
            d["fake"] = k
            d["success"] = bool(sol.success)
            d["nfev"] = int(sol.nfev)
            rows.append(d)
            stat_x.append(x)
            if verbose and (k + 1) % 25 == 0:
                print(f"  {tic} fake {k+1}/{n_fake} elapsed {time.time()-t0:.0f}s "
                      f"P med {np.median([r['P'] for r in rows]):.1f} e med {np.median([r['e'] for r in rows]):.3f} "
                      f"chi2med {np.median([r['chi2'] for r in rows]):.0f}", flush=True)
        except Exception as ex:
            print("fake failed", k, repr(ex), flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(L.TEAM / f"four_hidden_fakes_{tic}.csv", index=False)
    if stat_x:
        np.save(L.TEAM / f"four_hidden_fakes_theta_{tic}.npy", np.array(stat_x))
    print(f"  {tic} done {len(rows)} fakes in {time.time()-t0:.0f}s", flush=True)
    return df, dr, fc


if __name__ == "__main__":
    args = sys.argv[1:]
    n = 500
    if args and args[0].startswith("n="):
        n = int(args[0][2:]); args = args[1:]
    tics = [int(x) for x in args] or L.TICS
    for tic in tics:
        run(tic, n_fake=n)
