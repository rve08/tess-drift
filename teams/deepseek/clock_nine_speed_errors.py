"""Approximate formal uncertainties of DeepSeek2's speed fits.

Refit their model at their best parameters with scipy least_squares and take
the covariance from the Jacobian (scaled by reduced chi2).  Only used to put
their P/e/date on the same 'within errors' footing as my clock errors.
"""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
CACHE = __import__("pathlib").Path("teams/deepseek2/cache/speeds9")
spd = pd.read_csv("teams/deepseek2/speeds_nine.csv").set_index("tic")
rows = []
for tic in TICS:
    d = pd.read_csv(CACHE / f"{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    t = d.loc[m, "obs_time_rv"].astype(float).values
    v = rv[m].values.astype(float)
    s = np.maximum(er[m].values.astype(float), 0.1)
    tref = float(t.min())
    r = spd.loc[tic]
    p0init = np.array([r.P, r.e, r.p0, r.gamma, r.A, r.B], float)

    def resid(p):
        P, e, p0, gamma, A, B = p
        M = 2 * np.pi * ((t - tref) / P - p0)
        E = O.kepler_E(M, e)
        den = 1 - e * np.cos(E)
        return (v - (gamma + A * np.cos(E) / den + B * np.sin(E) / den)) / s

    lo = np.array([300.0, 0.0, -10.0, -np.inf, -np.inf, -np.inf])
    hi = np.array([6000.0, 0.9, r.p0 + 10.0, np.inf, np.inf, np.inf])
    sol = least_squares(resid, p0init, bounds=(lo, hi), max_nfev=500, xtol=1e-12, ftol=1e-12)
    chi2 = float(sol.fun @ sol.fun)
    n = len(t)
    dof = max(1, n - 6)
    J = sol.jac
    try:
        cov = np.linalg.inv(J.T @ J) * max(1.0, chi2 / dof)
        perr, eerr, p0err = np.sqrt(np.maximum(np.diag(cov)[:3], 0))
        # date error: date = tref_btjd + p0 * P
        gP, ge, gp = r.p0, 0.0, r.P
        date_err = float(np.sqrt(gP * gP * perr * perr + gp * gp * p0err * p0err +
                                  2 * gP * gp * cov[0, 2]))
    except Exception as ex:
        perr = eerr = p0err = date_err = np.nan
    rows.append(dict(tic=int(tic), n=n, chi2_fit=chi2, chi2_csv=float(r.chi2_orbit),
                     dchi2_diff=chi2 - float(r.chi2_orbit),
                     P_fit=float(sol.x[0]), P_csv=float(r.P), P_err_fit=float(perr),
                     e_fit=float(sol.x[1]), e_csv=float(r.e), e_err_fit=float(eerr),
                     p0_err_fit=float(p0err), date_err_fit=date_err))
    print(tic, "chi2 fit/csv", round(chi2, 2), round(float(r.chi2_orbit), 2),
          "P", round(sol.x[0], 2), "+-", round(float(perr), 1),
          "e", round(sol.x[1], 3), "+-", round(float(eerr), 3),
          "date_err", round(date_err, 1), flush=True)
pd.DataFrame(rows).to_csv("teams/deepseek/clock_nine_speed_errors.csv", index=False)
