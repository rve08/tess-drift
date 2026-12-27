"""Corrected-period dark-disc model fits.

The orbit period used in the Kepler equation is the *observed* fade period
(Gaia's 581.514 d has +-2.8 d and differs by 0.76 sigma; the eclipses fix the
period to 0.7 d).  The Gaia eccentricity, inclination, omega and node are kept.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import disc_model_fit as F
import disc_model_lib as D
from disc_model_fit2 import get_data

RS = F.RS

# orbit shape from Gaia, but period and epoch set by the observed fades
GEO = {}
for star, orb in [("A", D.A_ORB), ("B", D.B_ORB)]:
    o = dict(orb)
    o["P"] = o["Pfade"]          # use the observed ephemeris period
    GEO[star] = D.Geo(o, 2.39034 if star == "A" else 1.073)


def mag_single(p, phi, star):
    lag, a, b, theta, tau, c0 = p
    x, y = GEO[star].xy(np.asarray(phi) - lag)
    f = D.cover_many(x, y, RS[star], a, b, theta)
    # only when the occultor is in front: z<0 in the Gaia orientation (the
    # branch preferred by the Gaia RVs, see text); the mask is applied at the
    # same shifted phase as the position.
    z = GEO[star].z(np.asarray(phi) - lag)
    front = (z < 0).astype(float)
    f = f * front
    return -2.5 * np.log10(1 - np.clip(f * tau, 0, 0.999)) + c0


def mag_multi(p, phi, star, n, fixed_lags=None):
    if fixed_lags is None:
        fixed_lags = [None] * n
    k = 0; T = np.ones(len(phi))
    for i in range(n):
        if fixed_lags[i] is None:
            lag = p[k]; k += 1
        else:
            lag = fixed_lags[i]
        a, b, theta, tau = p[k:k + 4]; k += 4
        x, y = GEO[star].xy(np.asarray(phi) - lag)
        f = D.cover_many(x, y, RS[star], a, b, theta)
        z = GEO[star].z(np.asarray(phi) - lag)
        f = f * (z < 0)
        T *= (1 - np.clip(f * tau, 0, 0.999))
    return -2.5 * np.log10(np.clip(T, 1e-3, 1)) + p[k]


def _fit(star, lags_bounds, bounds, n, fixed_lags, nstarts, seed, max_nfev=500):
    d = get_data(star)
    phi = d.phi.values; y = d.dmag.values; s = d.sig.values
    rng = np.random.default_rng(seed)
    lo = []; hi = []
    for i in range(n):
        if fixed_lags is None or fixed_lags[i] is None:
            lo.append(lags_bounds[i][0]); hi.append(lags_bounds[i][1])
        lo += [0.005, 0.005, -np.pi, 0.0]; hi += [3.0, 3.0, np.pi, 1.0]
    lo += [-0.15]; hi += [0.15]
    lo = np.array(lo); hi = np.array(hi)
    starts = []
    # a few deterministic starts
    for scale in [0.05, 0.12, 0.25, 0.5]:
        st = []
        for i in range(n):
            if fixed_lags is None or fixed_lags[i] is None:
                lb, hb = lags_bounds[i]
                centre = 0.0 if i == 0 else 0.25
                st.append(np.clip(centre, lb + 1e-3, hb - 1e-3))
            st += [scale, scale * 0.8, rng.uniform(-1, 1), 0.5]
        st.append(-0.02)
        starts.append(np.array(st, float))
    for _ in range(nstarts):
        st = []
        for i in range(n):
            if fixed_lags is None or fixed_lags[i] is None:
                lb, hb = lags_bounds[i]
                if i == 0:
                    st.append(rng.uniform(max(lb, -0.02), min(hb, 0.05)))
                else:
                    st.append(rng.uniform(max(lb, 0.10), min(hb, 0.45)))
            st += [np.exp(rng.uniform(np.log(0.03), np.log(0.45))),
                   np.exp(rng.uniform(np.log(0.02), np.log(0.45))),
                   rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.9)]
        st.append(rng.uniform(-0.07, 0.02))
        starts.append(np.array(st, float))
    best = None
    for st in starts:
        st = np.clip(st, lo + 1e-6, hi - 1e-6)
        sol = least_squares(lambda p: (mag_multi(p, phi, star, n, fixed_lags) - y) / s,
                            st, bounds=(lo, hi), max_nfev=max_nfev,
                            xtol=1e-10, ftol=1e-10)
        chi = float(sol.fun @ sol.fun)
        if best is None or chi < best[0]:
            best = (chi, sol.x.copy())
    return best


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "single"
    if mode == "single":
        for star in ["A", "B"]:
            d = get_data(star); N = len(d)
            for laglo, laghi, tag in [(-0.35, 0.05, "far"), (0.0, 0.45, "near")]:
                # call _fit with n=1 but single-model mask
                def fit1(laglo, laghi):
                    rng = np.random.default_rng(5)
                    lo = np.array([laglo, 0.005, 0.005, -np.pi, 0.0, -0.15])
                    hi = np.array([laghi, 3.0, 3.0, np.pi, 1.0, 0.15])
                    sd = get_data(star); phi = sd.phi.values; y = sd.dmag.values; s = sd.sig.values
                    starts = []
                    for scale in [0.05, 0.12, 0.25, 0.5, 0.8]:
                        starts.append([(laglo + laghi) / 2, scale, scale * 0.8, 0, 0.5, -0.02])
                    for _ in range(45):
                        starts.append([rng.uniform(laglo, laghi),
                                       np.exp(rng.uniform(np.log(0.03), np.log(1.5))),
                                       np.exp(rng.uniform(np.log(0.01), np.log(1.0))),
                                       rng.uniform(-np.pi, np.pi), rng.uniform(0.1, 0.95),
                                       rng.uniform(-0.07, 0.02)])
                    best = None
                    for st in starts:
                        st = np.clip(np.array(st, float), lo + 1e-6, hi - 1e-6)
                        sol = least_squares(lambda p: (mag_single(p, phi, star) - y) / s, st,
                                            bounds=(lo, hi), max_nfev=500,
                                            xtol=1e-11, ftol=1e-11)
                        chi = float(sol.fun @ sol.fun)
                        if best is None or chi < best[0]:
                            best = (chi, sol.x.copy())
                    return best
                chi, p = fit1(laglo, laghi)
                print(star, tag, "chi2", round(chi, 1), "BIC", round(chi + 6 * np.log(N), 1),
                      "lag,a,b,theta,tau,c0", np.round(p, 3), flush=True)
