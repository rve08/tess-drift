"""62-ds-a: outer orbit from own clock + dips WITH the Gaia DR4 prior covariance."""
from __future__ import annotations

import pathlib
import re

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.linalg import cholesky, solve_triangular

import dm_sge_outerfit3 as O

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = pd.read_csv(TEAM / "cache" / "dm_sge" / "nss_two_body_orbit.csv")
row = GAIA[GAIA.solution_type == "Orbital"].iloc[0]
v = np.array([float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", str(row.correlations))])
M = np.eye(12); k = 0
for j in range(1, 12):
    for i in range(j):
        M[i, j] = M[j, i] = v[k]; k += 1
ix = [5, 6, 7, 9]  # P, Tp, e, omega
corr4 = M[np.ix_(ix, ix)]
mu4 = np.array([row.period, row.t_periastron + 936.875, row.eccentricity,
                np.deg2rad(row.arg_periastron)])
sig4 = np.array([row.period_error, row.t_periastron_error, row.eccentricity_error,
                 np.deg2rad(row.arg_periastron_error)])
cov4 = corr4 * np.outer(sig4, sig4)
L4 = cholesky(cov4, lower=True)


def prior_res(q):
    th = np.array([q[2], q[5], q[3], q[4]])
    z = solve_triangular(L4, th - mu4, lower=True)
    return z


def resid_with_prior(q, with_dips=True, sd=O.SIG_DIP):
    return np.r_[O.resid(q, with_dips, sd), prior_res(q)]


def main():
    x0 = np.load(TEAM / "dm_sge_outerfit3_joint.npy")
    rc = least_squares(lambda q: resid_with_prior(q, True), x0, bounds=(O.LO, O.HI),
                       x_scale="jac", max_nfev=1500)
    chi = np.sum(rc.fun**2)
    print("JOINT+GAIA prior chi2 %.2f  P %.4f e %.4f om %.2f Tp %.2f Amp %.1fs Pin %.8f cp %.1fs cs %.1fs delta %.3f" %
          (chi, rc.x[2], rc.x[3], np.degrees(rc.x[4]), rc.x[5], rc.x[6] * 86400,
           rc.x[0], rc.x[7] * 86400, rc.x[8] * 86400, rc.x[9]))
    print("  data chi2 %.1f, prior chi2 %.2f -> %s" %
          (np.sum(O.resid(rc.x, True, O.SIG_DIP)**2), np.sum(prior_res(rc.x)**2),
           np.round(prior_res(rc.x), 2)))
    np.save(TEAM / "dm_sge_outerfit4_best.npy", rc.x)

    # profile P with prior: try BOTH the global best start and the previous-grid start,
    # keep the lower chi2 (there are two local branches separated by ~180 deg in omega).
    rows = []
    idx = [0, 1, 3, 4, 5, 6, 7, 8, 9]
    lo = np.array(O.LO)[idx]; hi = np.array(O.HI)[idx]
    prev = rc.x.copy()
    for P in np.arange(132.50, 134.501, 0.025):
        best = None
        for starter in [rc.x, prev]:
            v0 = np.clip(starter[idx], lo + 1e-9, hi - 1e-9)

            def rr(v):
                q = np.empty(10); q[idx] = v; q[2] = P
                return resid_with_prior(q, True)

            r = least_squares(rr, v0, bounds=(lo, hi), x_scale="jac", max_nfev=500)
            q = np.empty(10); q[idx] = r.x; q[2] = P
            c2 = np.sum(r.fun**2)
            if best is None or c2 < best[0]:
                best = (c2, q)
        c2, q = best
        rows.append(dict(P=P, chi2=c2, e=q[3], om_deg=np.degrees(q[4]), Tp=q[5],
                         amp_s=q[6] * 86400, data_chi2=np.sum(O.resid(q, True, O.SIG_DIP)**2),
                         prior_chi2=np.sum(prior_res(q)**2)))
        prev = q.copy()
        if abs(P * 4 - round(P * 4)) < 1e-6:
            print("  P %.3f chi2 %.1f e %.3f om %.1f Tp %.1f prior %.1f" %
                  (P, c2, q[3], np.degrees(q[4]), q[5], rows[-1]["prior_chi2"]), flush=True)
    prof = pd.DataFrame(rows)
    prof.to_csv(TEAM / "dm_sge_profileP_prior.csv", index=False)
    imin = prof.chi2.idxmin()
    print("best P %.4f chi2 %.2f" % (prof.P.iloc[imin], prof.chi2.iloc[imin]))
    print(prof[["P", "chi2", "e", "om_deg", "Tp", "amp_s", "prior_chi2"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
