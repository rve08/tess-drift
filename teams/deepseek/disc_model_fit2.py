"""Independent simple ellipse-on-the-orbit fits for the two dark-disc stars.

Same data and measure for all models: the 0.02-phase binned ASAS-SN light curve
(built in disc_model_fit.binned_curve) with an added 0.03 mag per-bin floor.
Models:
  single      one soft-edged projected ellipse, free centre phase (lag) and shape
  single_bound the same, with the outer radius limited to the companion's
              Pichardo et al. stability radius (computed from the fit orbit)
  clouds      one narrow ellipse + N broad lagged ellipses (dust clouds/stream)
  band        a fixed band on the sky (outer disc / standing screen)
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import disc_model_fit as F
import disc_model_lib as D

SIG_FLOOR = 0.03
RS = F.RS
GEO = F.GEO


def get_data(star):
    d = F.binned_curve(star)
    d["sig"] = np.hypot(d["err"].values, SIG_FLOOR)
    return d


def orbit_xy(phi, star, lag):
    return GEO[star].xy(np.asarray(phi) - lag)


def cover_model(phi, star, lag, a, b, theta, tau):
    x, y = orbit_xy(phi, star, lag)
    f = D.cover_many(x, y, RS[star], a, b, theta)
    return -2.5 * np.log10(1 - np.clip(f * tau, 0, 0.999))


def single_resid(p, phi, y, s, star):
    lag, a, b, theta, tau = p
    return (cover_model(phi, star, lag, a, b, theta, tau) - y) / s


def fit_single(star, data, bound=None, nstarts=40, seed=1):
    """Bound: None or (amax, bmax) in AU.  lag is in cycles."""
    phi = data.phi.values; y = data.dmag.values; s = data.sig.values
    rng = np.random.default_rng(seed)
    lo = np.array([-0.3, 0.005, 0.005, -np.pi, 0.0])
    hi = np.array([0.3, 3.0, 3.0, np.pi, 1.0])
    if bound is not None:
        hi[1] = hi[2] = bound
    starts = [[0.0, 0.3, 0.25, 0.0, 0.7], [0.0, 0.5, 0.15, 0.0, 0.6],
              [0.0, 0.8, 0.1, 0.5, 0.4], [0.0, 1.2, 0.1, -0.5, 0.5],
              [0.0, 0.3, 0.4, 1.0, 0.5], [0.0, 0.15, 0.1, 0.0, 0.8]]
    for _ in range(nstarts):
        st = np.array([rng.uniform(-0.1, 0.1),
                       np.exp(rng.uniform(np.log(0.03), np.log(min(1.5, hi[1])))),
                       np.exp(rng.uniform(np.log(0.01), np.log(min(1.0, hi[2])))),
                       rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.95)])
        starts.append(st)
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), lo + 1e-5, hi - 1e-5)
        try:
            sol = least_squares(single_resid, st, args=(phi, y, s, star),
                                bounds=(lo, hi), max_nfev=800, xtol=1e-11, ftol=1e-11)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy())
        except Exception as ex:
            print("  fail", ex)
    return best


def model_clouds(phi, star, pars, n):
    """pars flat: for each cloud (lag,a,b,theta,tau).  Optical depths add."""
    tau_tot = np.zeros(len(phi))
    # work in transmission: multiplicative
    T = np.ones(len(phi))
    for i in range(n):
        lag, a, b, theta, tau = pars[5 * i:5 * i + 5]
        x, y = GEO[star].xy(np.asarray(phi) - lag)
        f = D.cover_many(x, y, RS[star], a, b, theta)
        T *= (1 - np.clip(f * tau, 0, 0.999))
    return -2.5 * np.log10(np.clip(T, 1e-3, 1))


def fit_clouds(star, data, n, fixed_lags=None, nstarts=25, seed=2, max_nfev=800):
    phi = data.phi.values; y = data.dmag.values; s = data.sig.values

    def unpack(p):
        q = []; k = 0
        for i in range(n):
            if fixed_lags is not None and fixed_lags[i] is not None:
                lag = fixed_lags[i]
            else:
                lag = p[k]; k += 1
            a, b, theta, tau = p[k:k + 4]; k += 4
            q += [lag, a, b, theta, tau]
        return q

    def resid(p):
        return (model_clouds(phi, star, unpack(p), n) - y) / s
    lo = []; hi = []
    for i in range(n):
        if fixed_lags is None or fixed_lags[i] is None:
            lo += [-0.3]; hi += [0.7]
        lo += [0.005, 0.005, -np.pi, 0.0]
        hi += [3.0, 3.0, np.pi, 1.0]
    lo = np.array(lo); hi = np.array(hi)
    rng = np.random.default_rng(seed)
    starts = []
    for _ in range(nstarts):
        st = []
        for i in range(n):
            if fixed_lags is None or fixed_lags[i] is None:
                st.append(rng.uniform(0.05, 0.45) if i else rng.uniform(-0.03, 0.03))
            st += [np.exp(rng.uniform(np.log(0.03), np.log(0.5))),
                   np.exp(rng.uniform(np.log(0.1), np.log(0.8))),
                   rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.9)]
        starts.append(np.array(st, float))
    best = None
    for st in starts:
        st = np.clip(st, lo + 1e-5, hi - 1e-5)
        try:
            sol = least_squares(resid, st, bounds=(lo, hi), max_nfev=max_nfev,
                                xtol=1e-10, ftol=1e-10)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy())
        except Exception as ex:
            print("  fail", ex)
    return best


if __name__ == "__main__":
    for star in ["A", "B"]:
        d = get_data(star)
        chi0 = float(((d.dmag.values) / d.sig.values) ** 2 @ np.ones(len(d)))
        # note: baseline of binned data is roughly zero, but compare with a constant fit
        const = np.sum((d.dmag.values / d.sig.values) ** 2)
        print("===", star, "N", len(d), "chi2 to zero", round(chi0, 1),
              "median sig", np.round(np.median(d.sig), 3))
        for tag, bnd in [("single free", None), ("single bound", 0.30)]:
            chi, p = fit_single(star, d, bound=bnd, nstarts=25)
            print(tag, "chi2", round(chi, 1), "rms", round(np.sqrt(chi / len(d)), 2),
                  "params lag,a,b,theta,tau", np.round(p, 3))
