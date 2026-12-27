"""Development: own vectorised eccentric-RV period search for TIC 32000625."""

from __future__ import annotations

import math
import time
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
RVFILE = ROOT / "teams" / "gpt" / "r5_rv_32000625.csv"
JITTER = 2.0


def load():
    d = pd.read_csv(RVFILE)
    t = d["t"].to_numpy(float)
    y = d["rv"].to_numpy(float)
    e = d["err"].to_numpy(float)
    ph = d["phase"].to_numpy(float)
    u = np.hypot(e, JITTER)
    return t, y, e, ph, u


def setup(t, ph, u):
    X = np.column_stack([np.ones(len(t)), np.cos(2 * np.pi * ph), np.sin(2 * np.pi * ph)])
    Xw = X / u[:, None]
    Q, _ = np.linalg.qr(Xw)
    return X, Q


def solve_kepler(M, e):
    """Vectorised Newton solution for E - e sin E = M, e < 1."""
    M = np.asarray(M, float)
    e = np.asarray(e, float)
    E = M + e * np.sin(M) + 0.5 * e * e * np.sin(2 * M)
    for _ in range(12):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = -f / fp
        E = E + dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def chi2_trials(t, ph, u, y, P, e, mu, tmean, Q):
    """Vectorised chi^2 for arrays of trial (P,e,mu)."""
    P = np.atleast_1d(np.asarray(P, float))
    e = np.atleast_1d(np.asarray(e, float))
    mu = np.atleast_1d(np.asarray(mu, float))
    if len(P) == 1:
        P = np.full(len(e), P[0])
    if len(mu) == 1:
        mu = np.full(len(e), mu[0])
    P, e, mu = np.broadcast_arrays(P, e, mu)
    T = len(P)
    n = len(t)
    M = 2.0 * np.pi * ((t[None, :] - tmean) / P[:, None] + mu[:, None])
    E = solve_kepler(M, e[:, None])
    cosE = np.cos(E)
    sinE = np.sin(E)
    den = 1.0 - e[:, None] * cosE
    b1 = cosE / den
    b2 = sinE / den
    # weighted and projected onto complement of inner nuisance design
    B1 = b1 / u[None, :]
    B2 = b2 / u[None, :]
    Bp1 = B1 - (B1 @ Q) @ Q.T
    Bp2 = B2 - (B2 @ Q) @ Q.T
    yw = y / u
    z = yw - Q @ (Q.T @ yw)
    zz = float(z @ z)
    a11 = np.sum(Bp1 * Bp1, axis=1)
    a22 = np.sum(Bp2 * Bp2, axis=1)
    a12 = np.sum(Bp1 * Bp2, axis=1)
    r1 = Bp1 @ z
    r2 = Bp2 @ z
    det = a11 * a22 - a12 * a12
    red = (a22 * r1 * r1 - 2.0 * a12 * r1 * r2 + a11 * r2 * r2) / det
    chi = zz - red
    return chi, zz


def resid_from_params(params, t, ph, u, y, tmean, Q):
    f, e, mu = params
    P = 1000.0 / f
    M = 2.0 * np.pi * ((t - tmean) / P + mu)
    E = solve_kepler(M, e)
    cosE = np.cos(E)
    sinE = np.sin(E)
    den = 1.0 - e * cosE
    b1 = cosE / den
    b2 = sinE / den
    B = np.column_stack([b1, b2]) / u[:, None]
    Bp = B - Q @ (Q.T @ B)
    yw = y / u
    z = yw - Q @ (Q.T @ yw)
    coef, *_ = np.linalg.lstsq(Bp, z, rcond=None)
    return z - Bp @ coef


def polish(params, t, ph, u, y, tmean, Q):
    """Local refinement of f=1000/P, e, mu."""
    x0 = np.array(params, float)
    lo = [1.0 / 3.0, 0.0, x0[2] - 1.0]
    hi = [10.0, 0.85, x0[2] + 1.0]
    lo[0] = max(lo[0], 1e-6)
    res = least_squares(resid_from_params, x0, bounds=(lo, hi),
                        args=(t, ph, u, y, tmean, Q),
                        max_nfev=120, xtol=1e-11, ftol=1e-11, gtol=1e-11)
    f, e, mu = res.x
    P = 1000.0 / f
    tp = tmean - mu * P
    return dict(P=P, e=float(e), mu=float(mu), tp=float(tp),
                chi2=float(np.sum(res.fun * res.fun)),
                nfev=int(res.nfev), success=bool(res.success))


def coarse_grid(freq_step=0.05, e_values=(0.0, 0.25, 0.5, 0.72, 0.85),
                n_mu=12, Pmin=100.0, Pmax=3000.0):
    fs = np.arange(1000.0 / Pmax, 1000.0 / Pmin + 1e-9, freq_step)
    P = 1000.0 / fs
    trials_P, trials_e, trials_mu = [], [], []
    for f in fs:
        for e in e_values:
            if e == 0.0:
                mus = np.array([0.0])
            else:
                mus = np.arange(n_mu) / n_mu
            for mu in mus:
                trials_P.append(1000.0 / f)
                trials_e.append(e)
                trials_mu.append(mu)
    return np.array(trials_P), np.array(trials_e), np.array(trials_mu)


if __name__ == "__main__":
    t, y, e, ph, u = load()
    X, Q = setup(t, ph, u)
    tmean = float(t.mean())
    for fs in [0.05, 0.02, 0.01]:
        P, ee, mu = coarse_grid(freq_step=fs)
        st = time.time()
        chi, zz = chi2_trials(t, ph, u, y, P, ee, mu, tmean, Q)
        k = int(np.argmin(chi))
        print(f"step={fs} trials={len(P)} time={time.time()-st:.2f}s "
              f"best P={P[k]:.2f} e={ee[k]:.2f} mu={mu[k]:.3f} chi={chi[k]:.3f} zz={zz:.2f}")
        # polish best coarse trial
        st = time.time()
        pr = polish([1000.0 / P[k], ee[k], mu[k]], t, ph, u, y, tmean, Q)
        print("   polish", pr, "time", round(time.time() - st, 3))
