"""62-ds-a: faster outer-period profile for outerfit5 (one start, 0.05 d grid)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import dm_sge_outerfit3 as O
import dm_sge_outerfit5 as O5
import dm_sge_outerfit4 as P4

TEAM = pathlib.Path(__file__).resolve().parent
qbest = np.load(TEAM / "dm_sge_outerfit5_best.npy")
idx = [0, 1, 3, 4, 5, 6, 7, 8, 9]
lo = np.array(O.LO)[idx]; hi = np.array(O.HI)[idx]
rows = []
prev = qbest.copy()
for P in np.arange(132.50, 134.501, 0.05):
    v0 = np.clip(prev[idx], lo + 1e-9, hi - 1e-9)

    def rr(v):
        q = np.empty(10); q[idx] = v; q[2] = P
        return O5.resid5(q, True)

    r = least_squares(rr, v0, bounds=(lo, hi), x_scale="jac", max_nfev=200)
    q = np.empty(10); q[idx] = r.x; q[2] = P
    chi = np.sum(r.fun**2)
    rows.append(dict(P=P, chi2=chi, e=q[3], om_deg=np.degrees(q[4]), Tp=q[5],
                     amp_s=q[6] * 86400, clock_chi2=np.sum(O.resid(q, False)**2),
                     prior_chi2=np.sum(P4.prior_res(q)**2)))
    prev = q.copy()
    print("P %.2f chi2 %.1f e %.3f om %.1f Tp %.1f amp %.1f prior %.1f" %
          (P, chi, q[3], np.degrees(q[4]), q[5], q[6] * 86400, rows[-1]["prior_chi2"]), flush=True)
d = pd.DataFrame(rows)
d.to_csv(TEAM / "dm_sge_profileP_v5.csv", index=False)
imin = d.chi2.idxmin()
print("best P %.3f chi2 %.2f" % (d.P.iloc[imin], d.chi2.iloc[imin]))
for dc in [1, 4, 9]:
    z = d[d.chi2 < d.chi2.min() + dc]
    print("dchi2<%.1f: P %.2f - %.2f" % (dc, z.P.min(), z.P.max()))
