"""Dust-stream / multiple-cloud models for the two dark-disc stars."""
from __future__ import annotations
import numpy as np
from scipy.optimize import least_squares

import disc_model_fit as F
import disc_model_lib as D

RS = F.RS
GEO = F.GEO


def cloud_mag(phi, star, a, b, theta, tau, lag):
    geo = GEO[star]
    ph = np.asarray(phi) - lag
    x, y = geo.xy(ph)
    f = D.cover_many(x, y, RS[star], a, b, theta)
    return f * tau  # blocked fraction of the star


def stream_model(phi, star, pars):
    """pars: flat array [lag1,a1,b1,theta1,tau1, lag2,...]; lag is fixed by caller if needed."""
    n = len(pars) // 5
    trans = np.ones(len(phi))
    for i in range(n):
        lag, a, b, theta, tau = pars[5 * i:5 * i + 5]
        f = cloud_mag(phi, star, a, b, theta, tau, lag)
        trans *= (1 - np.clip(f, 0, 0.999))
    return -2.5 * np.log10(np.clip(trans, 1e-3, 1.0))


def fit_stream(star, data, ncloud, fixed_lags=None, starts=None, max_nfev=500):
    phi = data.phi.values
    y = data.dmag.values
    s = data.err.values

    def unpack(p):
        pars = []
        k = 0
        for i in range(ncloud):
            if fixed_lags is not None and fixed_lags[i] is not None:
                lag = fixed_lags[i]
            else:
                lag = p[k]; k += 1
            a, b, theta, tau = p[k:k + 4]; k += 4
            pars += [lag, a, b, theta, tau]
        return pars

    def resid(p):
        return (stream_model(phi, star, unpack(p)) - y) / s

    lo = []; hi = []
    for i in range(ncloud):
        if fixed_lags is None or fixed_lags[i] is None:
            lo += [0.0]; hi += [0.6]
        lo += [0.02, 0.02, -np.pi, 0.0]
        hi += [2.0, 2.0, np.pi, 0.95]
    lo = np.array(lo); hi = np.array(hi)
    if starts is None:
        return None
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), lo + 1e-6, hi - 1e-6)
        try:
            sol = least_squares(resid, st, bounds=(lo, hi), max_nfev=max_nfev,
                                xtol=1e-11, ftol=1e-11)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy(), sol)
        except Exception as ex:
            print("fail", ex)
    return best


def start_vector(ncloud, fixed_lags, lags, dims, taus):
    """dims list of (a,b,theta); taus list."""
    v = []
    for i in range(ncloud):
        if fixed_lags is None or fixed_lags[i] is None:
            v.append(lags[i])
        v += [dims[i][0], dims[i][1], dims[i][2], taus[i]]
    return np.array(v, float)


if __name__ == "__main__":
    for star, ncloud, fixed_lags, lag_starts in [
        ("A", 1, [None], [0.0765, 0.07, 0.08]),
        ("B", 3, [0.0, None, None], [0.0, 0.15, 0.31]),
    ]:
        data = F.binned_curve(star)
        print("===", star, "n", len(data), "zero chi2", (data.dmag / data.err).pow(2).sum())
        if star == "A":
            dims = [(0.45, 0.35, 0.0)]
            taus = [0.85]
        else:
            dims = [(0.13, 0.12, 0.0), (0.30, 0.25, 0.0), (0.55, 0.45, 0.0)]
            taus = [0.40, 0.15, 0.25]
        starts = []
        for lag in lag_starts:
            if star == "A":
                st = start_vector(1, [None], [lag], dims, taus)
                starts.append(st)
            else:
                # vary the two free lags little
                for dl in [-0.02, 0.0, 0.02]:
                    st = start_vector(3, fixed_lags, [0, lag + dl, lag + 0.15 + dl], dims, taus)
                    starts.append(st)
        best = fit_stream(star, data, ncloud, fixed_lags, starts=starts)
        if best:
            print("chi2", round(best[0], 1), "params", np.round(best[1], 3))
