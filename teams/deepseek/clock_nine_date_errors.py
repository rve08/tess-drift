"""Accurate formal date uncertainties for my clock fits from full covariance."""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import clock_nine_lib as L
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
oc = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
md = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic")
rows = []
for tic in TICS:
    g = oc[oc.tic == tic].sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.values.astype(float); y = g.delay_s.values.astype(float)
    sig = g.delay_err_s.values.astype(float); ist = (g.instrument.values == "TESS").astype(float)
    tmean = t.mean()
    m = md.loc[tic]
    P0, e0, phi0 = float(m.P_out), float(m.e), float(m.phi0)
    c2, co5 = O.orbit_chi2_fixed(t, y, sig, ist, P0, e0, phi0)

    def resid(p):
        P, ee, phi = p[:3]
        x = (t - tmean) / 1000.0
        M = 2 * np.pi * (t - tmean) / P + phi
        E = O.kepler_E(M, ee)
        b1 = np.cos(E) - ee
        b2 = np.sqrt(1 - ee * ee) * np.sin(E)
        A = np.column_stack([np.ones(len(t)), x, ist, b1, b2])
        return (y - A @ p[3:]) / sig

    p0 = np.r_[P0, e0, phi0, co5]
    lo = np.r_[300.0, 0.0, phi0 - 4 * np.pi, -np.inf * np.ones(5)]
    hi = np.r_[6000.0, 0.85, phi0 + 4 * np.pi, np.inf * np.ones(5)]
    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=300, xtol=1e-11, ftol=1e-11)
    J = sol.jac
    chi2 = float(sol.fun @ sol.fun)
    cov = np.linalg.inv(J.T @ J) * max(1.0, chi2 / max(1, len(t) - len(p0)))
    P, ee, phi = sol.x[:3]
    gvec = np.zeros(len(sol.x)); gvec[0] = -phi / (2 * np.pi); gvec[2] = -P / (2 * np.pi)
    date_err = float(np.sqrt(gvec @ cov @ gvec))
    rows.append(dict(tic=int(tic), P_err_full=float(np.sqrt(cov[0, 0])), e_err_full=float(np.sqrt(cov[1, 1])),
                     phi_err_full=float(np.sqrt(cov[2, 2])), date_err_full=date_err,
                     chi2_refit=chi2))
    print(tic, "P_err", round(np.sqrt(cov[0, 0]), 2), "e_err", round(np.sqrt(cov[1, 1]), 3),
          "date_err", round(date_err, 1))
pd.DataFrame(rows).to_csv(L.TEAM / "clock_nine_date_errors.csv", index=False)
