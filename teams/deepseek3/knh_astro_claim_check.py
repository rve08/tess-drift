"""Fit the claimed lap to our Gaia epoch-astrometry data (stretch/date at fixed P)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import knh_astrometry as A

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "kill_next_hidden"
CLAIM = {"390299306": 1615.0, "190498704": 2695.0, "45813458": 1970.0,
         "32304746": 2326.0, "144637761": 6498.0, "122501841": 7000.0,
         "50492743": 1787.0, "278520683": 14000.0}
TICS = ["390299306"] + [t for t in A.TGT.ID if t != "390299306"]


def main():
    rows = []
    for tic in TICS:
        V, skipped = A.load(A.GAIA / f"{tic}_ASTROMETRY.csv")
        t = np.array([v["t"] for v in V]); psi = np.array([v["psi"] for v in V])
        pf = np.array([v["pf"] for v in V]); w = np.array([v["w"] for v in V])
        sig = np.array([v["e"] for v in V])
        X0 = A.design_null(t, psi, pf, 1)
        q0, r0, chi20 = A.fit_linear(X0, w, sig)
        P = CLAIM[tic]
        best = (np.inf, 0.0, 0.0)
        for e in np.linspace(0, 0.9, 19):
            for M0 in np.linspace(0, 2 * np.pi, 36, endpoint=False):
                X = np.column_stack([X0, A.design_orb_ecc(t, psi, P, e, M0)])
                q, r, ch = A.fit_linear(X, w, sig)
                if ch < best[0]:
                    best = (ch, e, M0)

        def res(theta):
            e = theta[0]; M0 = theta[1]
            X = np.column_stack([X0, A.design_orb_ecc(t, psi, P, e, M0)])
            return A.fit_linear(X, w, sig)[1] / sig

        try:
            rr = least_squares(res, [best[1], best[2]],
                               bounds=([0.0, best[2] - np.pi], [0.9, best[2] + np.pi]),
                               max_nfev=200, diff_step=1e-5)
            e, M0 = rr.x; chi = float(rr.fun @ rr.fun)
            if chi > best[0]:
                chi, e, M0 = best
        except Exception:
            chi, e, M0 = best
        tmean = t.mean()
        tp0 = -M0 * P / (2 * np.pi)
        tperi = tp0 + np.round((tmean - tp0) / P) * P
        dchi = chi20 - chi
        print(tic, "n", len(t), "null", round(chi20, 1), "fixedclaim chi2", round(chi, 1),
              "dchi2 null-claim", round(dchi, 1), "e", round(float(e), 3), "tperi", round(float(tperi), 1),
              flush=True)
        rows.append(dict(tic=tic, n=len(t), chi2_null=chi20, chi2_fixed_claim=chi,
                         dchi2_claim=dchi, e_fixed_claim=float(e), tperi_claim=float(tperi)))
        pd.DataFrame(rows).to_csv(TEAM / "knh_astro_claim_check.csv", index=False)


if __name__ == "__main__":
    main()
