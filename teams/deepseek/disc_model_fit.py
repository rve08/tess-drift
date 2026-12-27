"""Fit simple projected-ellipse occultor models to the phase-folded ASAS-SN light curves."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import disc_model_lib as D

RSUN_AU = D.RSUN_AU
# radii used for the two stars (R_sun)
RS = {"A": 5.31 * RSUN_AU, "B": 3.8 * RSUN_AU}
# geometry with nominal masses
GEO = {"A": D.Geo(D.A_ORB, 2.39034), "B": D.Geo(D.B_ORB, 1.073)}
RH = {"A": 0.871, "B": 0.759}   # Hill radius at the fade distance (AU), nominal


def binned_curve(star, binw=0.02):
    if star == "A":
        path = "cache/kill_dark_disc/asassn.csv"
        T0, P = D.A_ORB["T0"], D.A_ORB["Pfade"]
    else:
        path = "../deepseek3/cache/asassn_7035080_lc.csv"
        T0, P = D.B_ORB["T0"], D.B_ORB["Pfade"]
    d = pd.read_csv(path, comment="#")
    d = d[(d.quality == 0) & (d.detected == 1) & np.isfinite(d.mag) &
          np.isfinite(d.mag_err) & (d.mag_err > 0)].copy()
    d["t"] = d.bjd - 2457000.0
    d["dm"] = d.mag - d.groupby(["band", "camera"], observed=True).mag.transform("median")
    d["phi"] = ((d.t - T0) / P) % 1.0
    d["bin"] = np.floor(d.phi / binw).astype(int)
    rows = []
    for k, g in d.groupby("bin"):
        if len(g) < 5:
            continue
        med = g.dm.median()
        mad = 1.4826 * np.median(np.abs(g.dm - med))
        rows.append(dict(phi=(k + 0.5) * binw, dmag=med, err=max(0.012, mad / np.sqrt(len(g))), n=len(g)))
    return pd.DataFrame(rows)


def fmt(z):
    return 10 ** z


def model_dmag(phi, star, a, b, theta, tau, lag=0.0, front=None):
    geo = GEO[star]
    ph = np.asarray(phi) - lag
    x, y = geo.xy(ph)
    f = D.cover_many(x, y, RS[star], a, b, theta)
    if front is not None:
        f = f * front(ph)
    f = np.clip(f * tau, 0, 0.999)
    return -2.5 * np.log10(1 - f)


def single_resid(p, phi, y, s, star, front=None, bounds_override=None):
    a, b, theta, tau = p
    m = model_dmag(phi, star, a, b, theta, tau, front=front)
    return (m - y) / s


def fit_single(star, data, amax=3.0, bmax=3.0, front=None, starts=None, verbose=False):
    phi = data.phi.values; y = data.dmag.values; s = data.err.values
    if starts is None:
        starts = [[1.3, 0.5, 0, 0.8], [1.3, 1.0, 0, 0.5], [0.5, 0.3, 0, 0.8],
                  [0.2, 0.1, 0, 0.9], [1.0, 1.0, 0, 0.5]]
    lo = [0.02, 0.02, -np.pi, 0.0]
    hi = [amax, bmax, np.pi, 1.0]
    best = None
    for st in starts:
        st = np.clip(np.array(st, float), np.array(lo) + 1e-6, np.array(hi) - 1e-6)
        try:
            sol = least_squares(single_resid, st, args=(phi, y, s, star, front),
                                bounds=(lo, hi), max_nfev=400, xtol=1e-12, ftol=1e-12)
            chi = float(sol.fun @ sol.fun)
            if best is None or chi < best[0]:
                best = (chi, sol.x.copy(), sol)
        except Exception as ex:
            if verbose:
                print("fail", ex)
    return best


def main():
    for star in ["A", "B"]:
        data = binned_curve(star)
        print("===", star, "bins", len(data), "chi2 zero", (data.dmag / data.err).pow(2).sum())
        # front mask: choose the sign branch that makes the observed fade the front conjunction
        if star == "B":
            front = lambda p: ((GEO[star].rho(p) >= 0) & (np.sin((lambda: 0)) if False else True)).astype(float)
        # We don't use a z mask at first (most generous for a companion disc: every overlap counts)
        for amax, bmax, tag in [(RH[star], RH[star], "bound"), (3.0, 3.0, "free")]:
            chi, p, sol = fit_single(star, data, amax, bmax, starts=[
                [min(0.8, amax), min(0.4, bmax), 0, 0.8],
                [min(1.3, amax), min(0.8, bmax), 0.5, 0.6],
                [min(0.2, amax), min(0.15, bmax), 0, 0.8],
                [min(1.0, amax), min(1.0, bmax), 0, 0.5]])
            print(tag, "chi2", round(chi, 1), "params a,b,theta,tau", np.round(p, 3))


if __name__ == "__main__":
    main()
