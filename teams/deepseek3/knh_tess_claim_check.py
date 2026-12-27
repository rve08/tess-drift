"""Score the claimed lap against our TESS-only eclipse-clock delays."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

import new_hidden_clock_orbit as O

TEAM = pathlib.Path(__file__).resolve().parent
TGT = pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv", dtype={"ID": str})
TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]
CLAIM = {"390299306": 1615.0, "190498704": 2695.0, "45813458": 1970.0,
         "32304746": 2326.0, "144637761": 6498.0, "122501841": 7000.0,
         "50492743": 1787.0, "278520683": 14000.0}
TM = pd.read_csv(TEAM / "knh_tess_models.csv", dtype={"tic": str}).set_index("tic") if (
    TEAM / "knh_tess_models.csv").exists() else None


def main():
    d = pd.read_csv(TEAM / "knh_clock_oc_unwrapped.csv", dtype={"tic": str})
    d = d[d.instrument == "TESS"]
    rows = []
    for tic in TICS:
        g = d[d.tic == tic].sort_values("t_centre").reset_index(drop=True)
        n = len(g)
        if n < 4:
            print(tic, "n", n, "skip")
            continue
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        cl = float(np.sum(((y - np.average(y, weights=1 / sig ** 2)) / sig) ** 2))
        P0 = CLAIM[tic]

        def chi(e, phi):
            c, co = O.orbit_chi2_fixed(t, y, sig, None, P0, e, phi)
            return c

        best = (np.inf, 0.0, 0.0)
        for e in np.linspace(0, 0.85, 18):
            for ph in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                c = chi(e, ph)
                if c < best[0]:
                    best = (c, e, ph)
        try:
            sol = least_squares(lambda x: np.sqrt(max(chi(min(max(x[0], 0), 0.85), x[1]), 0)),
                                [best[1], best[2]], bounds=([0.0, 0.0], [0.85, 2 * np.pi]),
                                max_nfev=100)
            cf, ef, phf = chi(sol.x[0], sol.x[1]), sol.x[0], sol.x[1]
            if cf > best[0]:
                cf, ef, phf = best
        except Exception:
            cf, ef, phf = best
        free = TM.loc[tic] if TM is not None and tic in TM.index else None
        dchi_claim = cl - cf
        print(tic, "n", n, "line", round(cl, 1), "claim P", P0, "chi2_fixed", round(cf, 1),
              "dchi_claim", round(dchi_claim, 1), "e_claimfit", round(ef, 3),
              ("freeP %.1f dchi %.1f dof %d" % (free.P, free.dchi2_orbit_par, free.dof)
               if free is not None and np.isfinite(free.get("P", np.nan)) else ""), flush=True)
        rows.append(dict(tic=tic, n=n, chi2_line=cl, chi2_fixed_claim=cf,
                         dchi2_claim=dchi_claim, e_fixed_claim=ef,
                         free_P=free.P if free is not None else np.nan,
                         free_dchi2=free.dchi2_orbit_par if free is not None else np.nan,
                         free_dof=free.dof if free is not None else np.nan,
                         free_P_err=free.P_err if free is not None else np.nan))
        pd.DataFrame(rows).to_csv(TEAM / "knh_tess_claim_check.csv", index=False)


if __name__ == "__main__":
    main()
