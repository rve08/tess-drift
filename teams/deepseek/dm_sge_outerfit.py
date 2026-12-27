"""62-ds-a: joint outer-orbit fit to own eclipse-clock O-C and third-star dip times."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import brentq, least_squares

TEAM = __import__("pathlib").Path(__file__).resolve().parent
D = pd.read_csv(TEAM / "dm_sge_timing2_f2_02048.csv")
p = D[D.kind == "p"]
co = np.polyfit(p.n.to_numpy() / 2, p.tobs.to_numpy(), 1)
d = D.copy()
d["oc"] = (d.tobs - (co[1] + d.n * co[0] / 2)) * 86400.0
ts = d.tobs.to_numpy(); oc = d.oc.to_numpy(); isp = (d.kind == "p").to_numpy().astype(float)

# own dip centres (main f2, mask 02048); s81 dip2 is truncated by a data gap
dip54 = np.array([2790.18033, 2791.02750])
dip81 = np.array([3525.49945, 3526.35])  # second: truncated fit 3526.358 +- .016, +0.85 from dip1
DIPS = [2790.6039, 3525.9247]


def solve_nu(E, e):
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def orbit(t, P, e, om, Tp):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = solve_nu(E, e)
    r = (1 - e * e) / (1 + e * np.cos(nu))
    return nu, r


def zshape(t, P, e, om, Tp):
    nu, r = orbit(t, P, e, om, Tp)
    return r * np.sin(nu + om)


def conj_time(P, e, om, Tp, target, node_sign):
    """Conjunction time with u=90 (node_sign=+1) or u=270 (-1) nearest to target."""
    # u=nu+om. Solve cos(u)=0 & sign sin(u)=node_sign -> u = sign*pi/2 (mod 2pi)
    # scan over mean anomaly near target
    tt = target + np.linspace(-1.5 * P, 1.5 * P, 3001)
    nu, _ = orbit(tt, P, e, om, Tp)
    f = np.cos(nu + om)
    idx = np.where(np.sign(f[1:]) != np.sign(f[:-1]))[0]
    best = None
    for i in idx:
        t0 = tt[i] + (tt[i + 1] - tt[i]) * (-f[i]) / (f[i + 1] - f[i])
        nu0, _ = orbit(np.array([t0]), P, e, om, Tp)
        s = np.sign(np.sin(nu0[0] + om))
        if s == node_sign:
            if best is None or abs(t0 - target) < abs(best - target):
                best = t0
    return best


def resid(q, sig_dip=0.08):
    P, e, om, Tp, amp, cp, cs, delta = q
    # clock: O-C = cp/cs + amp * zshape (amp in seconds)
    zz = zshape(ts, P, e, om, Tp)
    r_oc = oc - (np.where(isp > 0, cp, cs) + amp * zz)
    r1 = r_oc / 17.0
    # dips: s54 = node +1 (front), s81 = node -1 (behind)
    tc54 = conj_time(P, e, om, Tp, DIPS[0] - delta, +1) + delta
    tc81 = conj_time(P, e, om, Tp, DIPS[1] - delta, -1) + delta
    r2 = np.array([tc54 - DIPS[0], tc81 - DIPS[1]]) / sig_dip
    return np.r_[r1, r2]


def run(sig_dip=0.08):
    p0 = [133.7, 0.0805, np.deg2rad(189.8), 956.24, 100.0, 0.0, 0.0, 0.0]
    lo = [132.0, 0.0, 0, 800, -500, -200, -200, -5]
    hi = [135.0, 0.4, 2 * np.pi, 1100, 500, 200, 200, 5]
    r = least_squares(lambda q: resid(q, sig_dip), p0, bounds=(lo, hi), x_scale="jac", max_nfev=300)
    print("sig_dip", sig_dip, "P %.4f e %.4f om %.2f Tp %.2f amp %.1f dchi %.1f" %
          (r.x[0], r.x[1], np.degrees(r.x[2]), r.x[3], r.x[4], np.sum(r.fun**2)))
    print("  cp cs delta", r.x[5:8], "resid_oc_rms", np.sqrt(np.mean(r.fun[:-2]**2)) * 17,
          "dip residuals", r.fun[-2:] * sig_dip)
    return r


if __name__ == "__main__":
    for sd in [0.04, 0.08, 0.15]:
        r = run(sd)
        print("  -> P 1sig ~ need profile")
