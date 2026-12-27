"""Model comparison for the dark-disc stars, with a common free baseline.

Measure: chi2 of the 0.02-phase binned ASAS-SN curves with a 0.03 mag floor,
plus k ln N (BIC).  All models get the same baseline offset c0.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import disc_model_fit as F
import disc_model_lib as D
from disc_model_fit2 import get_data

RS = F.RS
GEO = F.GEO


def cloud_mags(phi, star, lag, a, b, theta, tau):
    x, y = GEO[star].xy(np.asarray(phi) - lag)
    f = D.cover_many(x, y, RS[star], a, b, theta)
    return -2.5 * np.log10(1 - np.clip(f * tau, 0, 0.999))


def model_single(p, phi, star):
    lag, a, b, theta, tau, c0 = p
    return cloud_mags(phi, star, lag, a, b, theta, tau) + c0


def model_multi(p, phi, star, n, fixed_lags=None):
    k = 0
    T = np.ones(len(phi)); shift = 0.0
    if fixed_lags is None:
        fixed_lags = [None] * n
    for i in range(n):
        if fixed_lags[i] is None:
            lag = p[k]; k += 1
        else:
            lag = fixed_lags[i]
        a, b, theta, tau = p[k:k + 4]; k += 4
        x, y = GEO[star].xy(np.asarray(phi) - lag)
        f = D.cover_many(x, y, RS[star], a, b, theta)
        T *= (1 - np.clip(f * tau, 0, 0.999))
    # the baseline offset is carried in the last parameter
    return -2.5 * np.log10(np.clip(T, 1e-3, 1)) + p[k]


def fit_generic(star, model, p0, lo, hi, seeds=60, rseed=4, max_nfev=800):
    """model(p, phi, star) -> predicted mags.  Random start drawn log-uniform in
    the geometric parameters declared by p0 (a,b,theta,tau blocks)."""
    d = get_data(star)
    phi = d.phi.values; y = d.dmag.values; s = d.sig.values
    rng = np.random.default_rng(rseed)

    def resid(p):
        return (model(p, phi, star) - y) / s

    best = None
    starts = [np.array(p0, float)]
    for _ in range(seeds):
        q = np.array(p0, float)
        # jitter everything a little; the explicit starts carry reasonable values
        # (we randomise the shape parameters in the caller if wanted)
        starts.append(q)
        break
    for st in starts:
        st = np.clip(st, np.array(lo) + 1e-6, np.array(hi) - 1e-6)
        sol = least_squares(resid, st, bounds=(np.array(lo), np.array(hi)),
                            max_nfev=max_nfev, xtol=1e-11, ftol=1e-11)
        chi = float(sol.fun @ sol.fun)
        if best is None or chi < best[0]:
            best = (chi, sol.x.copy())
    return best


def fit_single2(star, nstarts=60, seed=11, amax=3.0, lagrange=(-0.35, 0.45)):
    d = get_data(star)
    phi = d.phi.values; y = d.dmag.values; s = d.sig.values
    rng = np.random.default_rng(seed)
    lo = np.array([lagrange[0], 0.005, 0.005, -np.pi, 0.0, -0.15])
    hi = np.array([lagrange[1], amax, amax, np.pi, 1.0, 0.15])
    starts = [[0.0, 0.3, 0.25, 0.0, 0.7, -0.02],
              [0.0, 0.5, 0.15, 0.0, 0.6, -0.02],
              [0.0, 0.8, 0.1, 0.5, 0.4, -0.02],
              [0.0, 0.15, 0.1, 0.0, 0.8, -0.02],
              [0.3, 0.08, 0.07, 0.0, 0.5, -0.02]]
    for _ in range(nstarts):
        starts.append([rng.uniform(*lagrange),
                       np.exp(rng.uniform(np.log(0.03), np.log(amax))),
                       np.exp(rng.uniform(np.log(0.01), np.log(min(1.0, ha := amax)))),
                       rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.95),
                       rng.uniform(-0.08, 0.03)])
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), lo + 1e-6, hi - 1e-6)
        sol = least_squares(lambda p: (model_single(p, phi, star) - y) / s, st,
                            bounds=(lo, hi), max_nfev=600, xtol=1e-11, ftol=1e-11)
        chi = float(sol.fun @ sol.fun)
        if best is None or chi < best[0]:
            best = (chi, sol.x.copy())
    return best


def fit_multi2(star, n, fixed_lags=None, nstarts=40, seed=12, max_nfev=800,
               ranges=None):
    """Fit n ellipses.  fixed_lags list of length n (None = free)."""
    d = get_data(star)
    phi = d.phi.values; y = d.dmag.values; s = d.sig.values
    rng = np.random.default_rng(seed)
    if fixed_lags is None:
        fixed_lags = [None] * n
    nfree = sum(1 for x in fixed_lags if x is None)
    lo = []; hi = []
    for i in range(n):
        if fixed_lags[i] is None:
            lo += [-0.35]; hi += [0.75]
        lo += [0.005, 0.005, -np.pi, 0.0]
        hi += [3.0, 3.0, np.pi, 1.0]
    lo += [-0.15]; hi += [0.15]
    lo = np.array(lo); hi = np.array(hi)
    # canonical starts: one narrow at 0, remaining broad
    starts = []
    for _ in range(nstarts):
        st = []
        for i in range(n):
            if fixed_lags[i] is None:
                if i == 0:
                    st.append(rng.uniform(-0.01, 0.03))
                else:
                    st.append(rng.uniform(0.1, 0.45))
            isfirst = (i == 0)
            if isfirst and star == "B":
                st += [np.exp(rng.uniform(np.log(0.03), np.log(0.15))),
                       np.exp(rng.uniform(np.log(0.02), np.log(0.15))),
                       rng.uniform(-1.0, 1.0), rng.uniform(0.2, 0.9)]
            else:
                st += [np.exp(rng.uniform(np.log(0.05), np.log(0.7))),
                       np.exp(rng.uniform(np.log(0.05), np.log(0.7))),
                       rng.uniform(-np.pi, np.pi), rng.uniform(0.05, 0.5)]
        st.append(rng.uniform(-0.08, 0.02))
        starts.append(np.array(st, float))
    best = None
    for st in starts:
        st = np.clip(st, lo + 1e-6, hi - 1e-6)
        try:
            sol = least_squares(lambda p: (model_multi(p, phi, star, n, fixed_lags) - y) / s,
                                st, bounds=(lo, hi), max_nfev=max_nfev,
                                xtol=1e-10, ftol=1e-10)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy())
        except Exception as ex:
            print(" fail", ex)
    return best


if __name__ == "__main__":
    rows = []
    for star in ["A", "B"]:
        d = get_data(star)
        N = len(d)
        chi0 = float(np.sum((d.dmag.values / d.sig.values) ** 2))
        cmean = float(np.sum(((d.dmag.values - d.dmag.mean()) / d.sig.values) ** 2))
        print("===", star, "N", N, "chi2 zero", round(chi0, 1),
              "chi2 constant", round(cmean, 1), "mean", round(d.dmag.mean(), 4))
        for amax in [3.0, 0.35, 0.30]:
            chi, p = fit_single2(star, nstarts=40, seed=11, amax=amax)
            k = 6
            print("single amax", amax, "chi2", round(chi, 1), "BIC", round(chi + k * np.log(N), 1),
                  "params", np.round(p, 3))
