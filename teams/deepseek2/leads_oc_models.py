"""O-C models for the two low-mass leads: linear, quadratic, sinusoid/Kepler."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

TEAM = pathlib.Path(__file__).resolve().parent


def get(tic, prov="QLP"):
    d = pd.read_csv(TEAM / f"lead_{tic}_{prov}_shifts.csv")
    n = d.nrep.to_numpy(float)
    t = d.t_primary.to_numpy(float)
    sig = d.err_sec.to_numpy(float)
    # linear ephemeris
    X = np.c_[np.ones_like(n), n]
    q, *_ = np.linalg.lstsq(X / sig[:, None], t / sig, rcond=None)
    oc = (t - X @ q)
    return d, t, oc, sig


def fit_oc(t, oc, sig, deg=2, weighted=True):
    tm = t.mean()
    yr = (t - tm) / 365.25
    X = np.array([yr**k for k in range(deg + 1)]).T
    if weighted:
        q, *_ = np.linalg.lstsq(X / sig[:, None], oc / sig, rcond=None)
        r = oc - X @ q
        chi2 = np.sum((r / sig) ** 2)
    else:
        q, *_ = np.linalg.lstsq(X, oc, rcond=None)
        r = oc - X @ q
        chi2 = np.sum(r * r)
    return q, r, chi2


def fit_sine(t, oc, sig, P0=2000.0, weighted=True):
    tm = t.mean()
    best = None
    for P in np.exp(np.linspace(np.log(400), np.log(60000), 400)):
        ph = 2 * np.pi * (t - tm) / P
        X = np.c_[np.ones_like(t), t - tm, np.cos(ph), np.sin(ph)]
        if weighted:
            q, *_ = np.linalg.lstsq(X / sig[:, None], oc / sig, rcond=None)
            r = oc - X @ q
            stat = np.sum((r / sig) ** 2)
        else:
            q, *_ = np.linalg.lstsq(X, oc, rcond=None)
            r = oc - X @ q
            stat = np.sum(r * r)
        if best is None or stat < best[0]:
            best = (stat, P, q, r)
    return best


if __name__ == "__main__":
    for tic in ("238878215", "76748236"):
        for prov in ("QLP", "TESS-SPOC"):
            d, t, oc, sig = get(tic, prov)
            print("\n=====", tic, prov, "n", len(t), "time", t.min(), t.max())
            # print O-C in seconds and formal error
            print(pd.DataFrame({"sec": d.sector, "t": t.round(1), "oc_s": (oc * 86400).round(1),
                                "err_s": sig.round(1)}).to_string(index=False))
            for deg in (1, 2, 3):
                q, r, chi2 = fit_oc(t, oc, sig, deg=deg, weighted=True)
                qu, ru, cu = fit_oc(t, oc, sig, deg=deg, weighted=False)
                print(f"  poly {deg}: weighted chi2 {chi2:.1f} (n={len(t)}), unweighted rms "
                      f"{ru.std()*86400:.1f} s; q(time yr)={np.round(qu * 86400, 3)}")
            # curvature in s/day^2 from quadratic (unweighted)
            q2, r2, _ = fit_oc(t, oc, sig, deg=2, weighted=False)
            print("  quadratic in s: c0 %.1f, c1 %.2f s/yr, c2 %.5f s/yr^2 ; second deriv %.5f s/day^2"
                  % tuple([q2[0]*86400, q2[1]*86400, q2[2]*86400, 2*q2[2]*86400/365.25**2]))
            best = fit_sine(t, oc, sig, weighted=False)
            print("  best unweighted sinusoid: P=%.0f d, rms=%.1f s, A=%.1f s"
                  % (best[1], best[3].std()*86400, np.hypot(best[2][2], best[2][3])*86400))
