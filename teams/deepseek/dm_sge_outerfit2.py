"""62-ds-a: robust joint outer-orbit fit (v2).

Clock O-C from own eclipse times and the two dip-pair mean times are fitted
with a Keplerian outer orbit (P,e,omega,Tp) and a light-time amplitude.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import brentq, least_squares
from scipy.stats import chi2 as chi2dist

TEAM = pathlib.Path(__file__).resolve().parent
D = pd.read_csv(TEAM / "dm_sge_timing2_f2_02048.csv")
pp = D[D.kind == "p"]
coef = np.polyfit(pp.n.to_numpy() / 2, pp.tobs.to_numpy(), 1)
d = D.copy()
d["oc"] = (d.tobs - (coef[1] + d.n * coef[0] / 2)) * 86400.0
ts = d.tobs.to_numpy(); oc = d.oc.to_numpy(); isp = (d.kind == "p").to_numpy().astype(float)
T0_CLOCK = coef[1]
SIG_OC = 17.0
DIPS = np.array([2790.6039, 3525.9247])
SIG_DIP = 0.08
LO = [132.0, 0.0, 0, 800, -500, -200, -200, -5]
HI = [135.0, 0.4, 2 * np.pi, 1100, 500, 200, 200, 5]


def orbit(t, P, e, om, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = (1 - e * e) / (1 + e * np.cos(nu))
    return nu, r


def zshape(t, P, e, om, Tp):
    nu, r = orbit(t, P, e, om, Tp)
    return r * np.sin(nu + om)


def conj_closest(P, e, om, Tp, target):
    """Time nearest target when u=nu+om is 90 or 270 deg (i.e. cos u = 0)."""
    nu0, _ = orbit(np.array([target]), P, e, om, Tp)
    u0 = nu0[0] + om
    # two roots per orbit: u=pi/2 and 3pi/2; pick closest in time.
    roots = []
    for ustar in [np.pi / 2, 3 * np.pi / 2]:
        k = np.round((u0 - ustar) / (2 * np.pi))
        uu = ustar + 2 * np.pi * k
        f = lambda t: orbit(np.array([t]), P, e, om, Tp)[0][0] + om - uu
        # bracket around target
        tt = target + np.linspace(-0.55 * P, 0.55 * P, 201)
        vals = np.array([f(x) for x in tt])
        idx = np.where(vals[:-1] * vals[1:] <= 0)[0]
        for i in idx:
            try:
                roots.append(brentq(f, tt[i], tt[i + 1]))
            except ValueError:
                pass
    if not roots:
        return np.nan
    return min(roots, key=lambda r: abs(r - target))


def resid(q, with_dips=True, sig_dip=SIG_DIP):
    P, e, om, Tp, amp, cp, cs, delta = q
    zz = zshape(ts, P, e, om, Tp)
    r_oc = oc - (np.where(isp > 0, cp, cs) + amp * zz)
    r = [r_oc / SIG_OC]
    if with_dips:
        tc = np.array([conj_closest(P, e, om, Tp, DIPS[i] - delta) + delta for i in range(2)])
        r.append((tc - DIPS) / sig_dip)
    return np.concatenate(r)


def fit_clock():
    p0 = [133.7, 0.0805, np.deg2rad(189.8), 956.24, 100.0, 0.0, 0.0, 0.0]
    lo, hi = LO, HI
    r = least_squares(lambda q: resid(q, False), p0, bounds=(lo, hi), x_scale="jac",
                      max_nfev=500)
    print("CLOCK-only: P %.4f e %.4f om %.2f Tp %.2f amp %.1f chi2 %.1f rms %.2f" %
          (r.x[0], r.x[1], np.degrees(r.x[2]), r.x[3], r.x[4], np.sum(r.fun**2),
           np.sqrt(np.mean(r.fun**2)) * SIG_OC))
    return r


def fit_joint(sig_dip=SIG_DIP):
    p0 = [133.7, 0.0805, np.deg2rad(189.8), 956.24, 100.0, 0.0, 0.0, 0.0]
    lo, hi = LO, HI
    r = least_squares(lambda q: resid(q, True, sig_dip), p0, bounds=(lo, hi), x_scale="jac",
                      max_nfev=1000)
    chi = np.sum(r.fun**2)
    noc = len(r.fun) - 2
    rmsoc = np.sqrt(np.mean(r.fun[:noc]**2)) * SIG_OC
    print("JOINT sigdip %.2f: P %.4f e %.4f om %.2f Tp %.2f amp %.1f chi2 %.1f rms_oc %.2f" %
          (sig_dip, r.x[0], r.x[1], np.degrees(r.x[2]), r.x[3], r.x[4], chi, rmsoc))
    print("   cp cs delta %.2f %.2f %.4f   dip res %s" %
          (r.x[5], r.x[6], r.x[7], np.round(r.fun[-2:] * sig_dip, 4)))
    return r


if __name__ == "__main__":
    rc = fit_clock()
    for sd in [0.04, 0.08, 0.15]:
        rj = fit_joint(sd)
        # profile P around the best joint
        bestP = rj.x[0]
        for dP in [-0.3, -0.15, -0.05, 0.05, 0.15, 0.3]:
            # fix P by adding penalty
            def rr(q):
                return np.r_[resid(q, True, sd), (q[0] - (bestP + dP)) / 1e-4]
            q = rj.x.copy(); q[0] = bestP + dP
            r2 = least_squares(rr, q, bounds=(LO, HI), x_scale="jac", max_nfev=400)
            print("     P %.3f dchi %.1f" % (r2.x[0], np.sum(r2.fun[:-1]**2) - chi))
