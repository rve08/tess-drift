"""Checks of the TESS timing curvature for TIC 376904498 (job 30-ds3-a).

1. Injection/recovery with the same whole-orbit template pipeline.
2. Same pipeline on independent reductions: SPOC SAP, TESS-SPOC PDCSAP, QLP SAP.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits

import tightest_tess_timing as tt

TEAM = pathlib.Path(__file__).resolve().parent
TESS = TEAM / "cache" / "tightest" / "tess"


def measure(t, y, e, K, label=""):
    phi = ((t - tt.T_REF) / tt.P0) % 1.0
    coef = tt.fit_template(phi, y, e, K)
    shifts = None
    for it in range(2):
        s0 = None if shifts is None else dict(zip(shifts["cycle"], shifts["shift_d"]))
        shifts = tt.fit_cycles(t, y, e, coef, K, s0).sort_values("cycle").reset_index(drop=True)
        coef = tt.align_and_rebuild(t, y, e, shifts, K)
    fits = tt.fit_poly(shifts)
    sel = (shifts["phase_span"].to_numpy() > 0.9) & (shifts["n"].to_numpy() >= max(40, 0.7 * shifts["n"].median()))
    t1 = shifts[sel]
    f2 = tt.fit_poly(t1)
    o = f2[2]
    print(
        f"{label}: K={K} ncyc={len(t1)} c2={o['coef'][2]:.4f} +- {np.sqrt(o['cov'][2,2]):.4f} "
        f"sig={o['coef'][2]/np.sqrt(o['cov'][2,2]):.2f} chi2red={o['chi2red']:.2f}",
        flush=True,
    )
    return shifts, f2


def load_col(path, col):
    d = fits.open(path)[1].data
    q = np.asarray(d["QUALITY"], int)
    t = np.asarray(d["TIME"], float)
    y = np.asarray(d[col], float)
    ename = col + "_ERR"
    if ename in d.columns.names:
        e = np.asarray(d[ename], float)
    else:
        e = np.full_like(y, np.nanstd(y[:1000]) if len(y) > 1000 else 1.0)
    m = (q == 0) & np.isfinite(t) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    print(path.name, col, "n", m.sum(), "median err", np.median(e[m]), "std", y[m].std(), flush=True)
    return t[m], y[m], e[m]


def main():
    t, y, e = tt.load()
    print("=== baseline SPOC PDCSAP ===")
    shifts0, f0 = measure(t, y, e, tt.KMAX, "SPOC PDCSAP")

    print("=== injection: quadratic c2=+0.30 s/d^2 ===")
    tm = t.mean()
    dt_days = 0.30 * (t - tm) ** 2 / 86400.0
    shifts, f = measure(t + dt_days, y, e, tt.KMAX, "inj quad +0.30")
    print("recovered c2 =", f[2]["coef"][2], "baseline", f0[2]["coef"][2], "difference", f[2]["coef"][2] - f0[2]["coef"][2], flush=True)

    print("=== injection: quadratic c2=-0.10 s/d^2 ===")
    dt_days = -0.10 * (t - tm) ** 2 / 86400.0
    shifts, f = measure(t + dt_days, y, e, tt.KMAX, "inj quad -0.10")
    print("recovered c2 =", f[2]["coef"][2], "difference", f[2]["coef"][2] - f0[2]["coef"][2], flush=True)

    print("=== injection: pure sinusoidal delay 100 s, P=180.29, phase 0 ===")
    dt_days = 100.0 * np.sin(2 * np.pi * (t - tm) / 180.29) / 86400.0
    shifts, f = measure(t + dt_days, y, e, tt.KMAX, "inj sine100")
    print("recovered c2 =", f[2]["coef"][2], flush=True)

    print("=== injections on 200-s data ===")
    for fname, col in [("TESS-SPOC_s0070.fits", "PDCSAP_FLUX"), ("QLP_s0070.fits", "SAP_FLUX")]:
        t2, y2, e2 = load_col(TESS / fname, col)
        shifts2, ff2 = measure(t2, y2, e2, 18, fname + " " + col)
        tm2 = t2.mean()
        dt2 = 0.30 * (t2 - tm2) ** 2 / 86400.0
        shifts3, ff3 = measure(t2 + dt2, y2, e2, 18, fname + " inj quad +0.30")
        print("  recovered difference c2 =", ff3[2]["coef"][2] - ff2[2]["coef"][2], flush=True)

    print("=== SPOC SAP (120 s) ===")
    t3, y3, e3 = load_col(TESS / "SPOC_s0070.fits", "SAP_FLUX")
    shifts4, ff4 = measure(t3, y3, e3, tt.KMAX, "SPOC SAP")


if __name__ == "__main__":
    main()
