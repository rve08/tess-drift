"""62-ds-a: fit outer orbit + inner node angle to the four third-star dip TIMES
using the sky geometry (no free geometric offset)."""
from __future__ import annotations

import numpy as np
from scipy.optimize import differential_evolution

import dm_sge_geometry as G

TOBS = np.array([2790.18033, 2791.02750, 3525.49945, 3526.350])
WINDOWS = [(2788.8, 2791.6), (2789.7, 2792.4), (3524.1, 3526.9), (3525.0, 3527.8)]
M_C = 1.0
SIG = 0.06


def eorb(t, P, e, om, Tp, inc, Om, a, sign=1):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(12):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = a * (1 - e * e) / (1 + e * np.cos(nu))
    u = nu + om
    X = r * (np.cos(Om) * np.cos(u) - np.sin(Om) * np.sin(u) * np.cos(inc))
    Y = r * (np.sin(Om) * np.cos(u) + np.cos(Om) * np.sin(u) * np.cos(inc))
    Z = r * np.sin(u) * np.sin(inc)
    return sign * X, sign * Y, sign * Z


def tmin_window(P, e, om, Tp, theta, sign_out, win, R_C=1.25):
    t = np.arange(win[0], win[1], 0.02)
    p = G.positions(t, theta, 1, sign_out)
    # positions() uses module globals; override them
    dA = np.hypot(p["X3"] - p["XA"], p["Y3"] - p["YA"]) - (G.R_A + R_C)
    dB = np.hypot(p["X3"] - p["XB"], p["Y3"] - p["YB"]) - (G.R_B + R_C)
    d = np.minimum(dA, dB)
    i = np.argmin(d)
    # local parabola
    if 0 < i < len(t) - 1:
        y0, y1, y2 = d[i - 1], d[i], d[i + 1]
        den = y0 - 2 * y1 + y2
        tc = t[i] + (0.5 * (y0 - y2) / den if den > 0 else 0) * 0.02
    else:
        tc = t[i]
    return tc, d[i]


def make_obj(sign_out):
    def obj(q):
        P, e, om, Tp, theta = q
        G.P_OUT = P; G.E_OUT = e; G.OM_OUT = om; G.TP_OUT = Tp
        G.M_C = M_C
        tot = 0.0
        for i in range(4):
            tc, dmin = tmin_window(P, e, om, Tp, theta, sign_out, WINDOWS[i])
            tot += ((tc - TOBS[i]) / SIG)**2
            if dmin > 0.5:
                tot += 25.0
        # Gaia prior (independent, P,Tp,e,omega marginal)
        tot += ((P - 133.252125) / 0.164935)**2
        tot += ((Tp - 956.241149) / 17.640965)**2
        tot += ((e - 0.08053) / 0.062013)**2
        dom = np.degrees((om - np.deg2rad(189.804535) + np.pi) % (2 * np.pi) - np.pi)
        tot += (dom / 47.8562)**2
        return tot
    return obj


if __name__ == "__main__":
    bounds = [(132.5, 134.5), (0, 0.35), (0, 2 * np.pi), (900.0, 1010.0), (0, 2 * np.pi)]
    for so in [+1, -1]:
        print("=== sign_out", so, flush=True)
        res = differential_evolution(make_obj(so), bounds, seed=42, maxiter=250, popsize=18,
                                     tol=1e-5, polish=False, workers=1, updating="immediate",
                                     disp=False)
        print("BEST sign", so, res.fun, "P %.4f e %.4f om %.1f Tp %.1f theta %.1f" %
              (res.x[0], res.x[1], np.degrees(res.x[2]), res.x[3], np.degrees(res.x[4])))
        np.save(f"teams/deepseek/dm_sge_geomfit_so{so}.npy", res.x)
