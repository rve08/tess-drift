"""57-ds3-a: own eclipse-centre timing, common-P fit, O-C and phase separation (C5/C2)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "odd_eclipses"
P_FID = 3.1632004
T0_FID = 1494.18614
r = pd.read_csv(D / "fit_results.csv")


def weighted_ls(X, y, e):
    w = 1.0 / np.asarray(e, float) ** 2
    X = np.asarray(X, float)
    A = X.T @ (w[:, None] * X)
    cov = np.linalg.inv(A)
    beta = cov @ (X.T @ (w * y))
    res = y - X @ beta
    dof = len(y) - X.shape[1]
    chi2 = float(np.sum((res / e) ** 2))
    scale = max(1.0, chi2 / dof) if dof > 0 else 1.0
    return beta, np.sqrt(np.diag(cov)), res, chi2, dof, scale


rows = []
for dataset in ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]:
    d = r[r.dataset == dataset].sort_values("sector")
    # cycle numbers from the fiducial ephemeris
    np_ = np.round((d.T_p.values - T0_FID) / P_FID).astype(int)
    # the secondary sits half a cycle from the primary: its cycle number is the
    # primary's integer cycle, i.e. subtract 0.5 P first (round-half-even bug fix)
    ns_ = np.round((d.T_s.values - T0_FID) / P_FID - 0.5).astype(int)
    print("==", dataset, list(zip(d.sector, np_, ns_)))
    # common P, separate T0 for p and s
    X = []
    y = []
    e = []
    typ = []
    for i, (_, row) in enumerate(d.iterrows()):
        X.append([1.0, 0.0, np_[i]])
        y.append(row.T_p)
        e.append(row.e_T_p)
        typ.append("p")
        X.append([0.0, 1.0, ns_[i]])
        y.append(row.T_s)
        e.append(row.e_T_s)
        typ.append("s")
    X = np.array(X)
    y = np.array(y)
    e = np.array(e)
    beta, err, res, chi2, dof, scale = weighted_ls(X, y, e)
    print(f"  common P = {beta[2]:.8f} +- {err[2]*scale**0.5:.8f} (scaled), "
          f"T0p={beta[0]:.6f} T0s={beta[1]:.6f}, chi2={chi2:.2f}/{dof}, scale={scale:.2f}")
    print(f"  phase sep = {((beta[1]-beta[0]) / beta[2]) % 1:.6f}; "
          f"P - P_fid = {beta[2]-P_FID:+.2e} d")
    for i in range(len(d)):
        rp = res[2 * i]
        rs = res[2 * i + 1]
        print(f"   S{int(d.sector.iloc[i])}: O-C_p={rp*86400:+8.2f}s (e {d.e_T_p.iloc[i]*86400:.1f}) "
              f"O-C_s={rs*86400:+8.2f}s (e {d.e_T_s.iloc[i]*86400:.1f}) "
              f"sep={d.phase_sep.iloc[i]:.6f}")
        rows.append(dict(dataset=dataset, sector=int(d.sector.iloc[i]), n_p=int(np_[i]), n_s=int(ns_[i]),
                         P_common=beta[2], e_P_common=err[2] * scale ** 0.5,
                         T0p=beta[0], T0s=beta[1],
                         och_p_s=rp * 86400, e_och_p_s=float(d.e_T_p.iloc[i] * 86400),
                         och_s_s=rs * 86400, e_och_s_s=float(d.e_T_s.iloc[i] * 86400),
                         phase_sep=float(d.phase_sep.iloc[i])))
    # per-type period slopes
    bp, ep, rp, cp, dp_, sp = weighted_ls(np_.reshape(-1, 1), d.T_p.values, d.e_T_p.values)
    bs, es, rs2, cs, ds_, ss = weighted_ls(ns_.reshape(-1, 1), d.T_s.values, d.e_T_s.values)
    print(f"  P_p only={bp[0]:.8f}+-{ep[0]*sp**0.5:.8f}  P_s only={bs[0]:.8f}+-{es[0]*ss**0.5:.8f}")
pd.DataFrame(rows).to_csv(D / "oe_och.csv", index=False)
