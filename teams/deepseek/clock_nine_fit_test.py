import time
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import clock_nine_orbit as O

# Kepler accuracy test
rng = np.random.default_rng(1)
M = rng.uniform(0, 2 * np.pi, (5, 5, 1000))
e = np.linspace(0, 0.85, 5)[:, None, None]
E = O.kepler_E(M, e)
print("Kepler max residual", np.max(np.abs(E - e * np.sin(E) - M)))


def fit_star(tic):
    d = pd.read_csv("teams/deepseek/clock_nine_oc.csv")
    g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.values.astype(float)
    y = g.delay_s.values.astype(float)
    sig = g.delay_err_s.values.astype(float)
    ist = (g.instrument.values == "TESS").astype(float)
    tmean = t.mean()
    cl, cp, col, cop = O.fit_linear_models(t, y, sig, ist)
    print(tic, "N", len(t), "line chi2", round(cl, 1), "par chi2", round(cp, 1),
          "par chi2red", round(cp / (len(t) - 4), 2))
    Pgrid = np.geomspace(300, 6000, 80)
    egrid = np.linspace(0, 0.85, 16)
    phigrid = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    t0 = time.time()
    chi2, prep = O.orbit_grid_real(t, y, sig, ist, Pgrid, egrid, phigrid)
    dt = time.time() - t0
    idx = np.unravel_index(np.argmin(chi2), chi2.shape)
    print("grid best chi2", round(chi2[idx], 1), "dchi2", round(cp - chi2[idx], 1),
          "P", round(Pgrid[idx[0]], 1), "e", round(egrid[idx[1]], 3),
          "phi", round(phigrid[idx[2]], 3), "time", round(dt, 2))
    # refine with least_squares using all params
    P0, e0, phi0 = Pgrid[idx[0]], egrid[idx[1]], phigrid[idx[2]]
    # linear coefficients at best
    c2, co5 = O.orbit_chi2_fixed(t, y, sig, ist, P0, e0, phi0)
    print("fixed chi2", c2, "coeff", np.round(co5, 1))
    # full residual function
    def resid(p):
        P, ee, phi = p[:3]
        x = (t - tmean) / 1000.0
        M = 2 * np.pi * (t - tmean) / P + phi
        E = O.kepler_E(M, ee)
        b1 = np.cos(E) - ee
        b2 = np.sqrt(1 - ee * ee) * np.sin(E)
        A = np.column_stack([np.ones(len(t)), x, ist, b1, b2])
        co = p[3:]
        return (y - A @ co) / sig
    p0 = np.r_[P0, e0, phi0, co5]
    lo = np.r_[300.0, 0.0, -4 * np.pi, -np.inf * np.ones(5)]
    hi = np.r_[6000.0, 0.85, 4 * np.pi, np.inf * np.ones(5)]
    t0 = time.time()
    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=300, xtol=1e-10, ftol=1e-10)
    print("refine chi2", round(sol.cost * 2, 2), "dchi2", round(cp - sol.cost * 2, 1),
          "P", round(sol.x[0], 2), "e", round(sol.x[1], 4), "phi", round(sol.x[2], 3),
          "time", round(time.time() - t0, 2), "nfev", sol.nfev)
    print("coef", np.round(sol.x[3:], 1))
    return g, sol, cp


if __name__ == "__main__":
    for tic in [354158980, 232530517, 28006159, 258090106]:
        fit_star(tic)
        print()
