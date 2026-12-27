"""Fit the claimed claude2 laps to our combined ASAS-SN+TESS eclipse-clock O-C."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import minimize

import new_hidden_clock_orbit as O

TEAM = pathlib.Path(__file__).resolve().parent
CLAIM = {"373241833": 2190.0, "351246771": 1776.0, "22042280": 2563.0,
         "152177726": 3085.0, "79180548": 4029.0, "380393525": 2787.0,
         "130734172": 975.0, "92628769": 3832.0}
TICS = ["373241833", "351246771", "22042280", "152177726",
        "79180548", "380393525", "130734172", "92628769"]


def main():
    oc = pd.read_csv(TEAM / "new_hidden_clock_oc_unwrapped.csv", dtype={"tic": str})
    models = pd.read_csv(TEAM / "new_hidden_clock_models.csv", dtype={"tic": str}).set_index("tic")
    rows = []
    for tic in TICS:
        g = oc[oc.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        P = CLAIM[tic]

        def chi(e, phi):
            return O.orbit_chi2_fixed(t, y, sig, ist, P, e, phi)[0]

        best = (np.inf, 0.0, 0.0)
        for e in np.linspace(0, 0.85, 18):
            for ph in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                c = chi(e, ph)
                if c < best[0]:
                    best = (c, e, ph)
        # local refine via Nelder-Mead on (e,phi)
        try:
            r = minimize(lambda x: chi(min(max(x[0], 0), 0.85), x[1]), [best[1], best[2]],
                         method="Nelder-Mead", options={"maxiter": 600, "xatol": 1e-6, "fatol": 1e-6})
            cf, ef, phf = float(r.fun), float(r.x[0]), float(r.x[1])
            if cf > best[0]:
                cf, ef, phf = best
        except Exception:
            cf, ef, phf = best
        tmean = t.mean()
        tperi = tmean - phf * P / (2 * np.pi)
        tperi += np.round((tmean - tperi) / P) * P
        best_chi = float(models.loc[tic, "chi2_orb"])
        best_P = float(models.loc[tic, "P_out"])
        print(tic, "claimP", P, "our clock bestP", round(best_P, 1),
              "chi2_claimP", round(cf, 1), "chi2_best", round(best_chi, 1),
              "dchi2 claim-best", round(cf - best_chi, 1),
              "e_claimP", round(ef, 3), "T0_claimP", round(float(tperi), 1),
              "chi2_par", round(models.loc[tic, "chi2_par"], 1), flush=True)
        rows.append(dict(tic=tic, claim_P=P, our_best_P=best_P,
                         chi2_at_claimP=cf, chi2_best=best_chi,
                         dchi2_claim_minus_best=cf - best_chi,
                         e_at_claimP=ef, T0_at_claimP=float(tperi),
                         chi2_par=float(models.loc[tic, "chi2_par"]),
                         clock_fake_p=None))
        pd.DataFrame(rows).to_csv(TEAM / "new_hidden_clock_claim_check.csv", index=False)


if __name__ == "__main__":
    main()
