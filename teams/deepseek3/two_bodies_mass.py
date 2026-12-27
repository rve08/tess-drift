"""Mass functions for the one-orbit solutions (and a hierarchy check)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import brentq

from two_bodies_lib import TEAM

G = 6.67430e-11
MSUN = 1.988409870698051e30


def mass_function(P_d, K_kms, e):
    P = P_d * 86400
    K = K_kms * 1000
    return P * K**3 * (1 - e * e) ** 1.5 / (2 * np.pi * G) / MSUN


def solve_m2(f, m_inner):
    return brentq(lambda m: m**3 / (m_inner + m) ** 2 - f, 1e-6, 1000)


tg = pd.read_csv(TEAM / "cache" / "new_hidden" / "targets.csv", dtype={"ID": str}).set_index("ID")
tied = pd.read_csv(TEAM / "two_bodies_tied_results.csv")
rows = []
for tic in ["130734172", "380393525", "351246771"]:
    for model in ["M1_linear", "M1_quad"]:
        r = tied[(tied.tic.astype(str) == tic) & (tied.model == model) & (tied.sign == -1)].iloc[0]
        f = mass_function(r.P, r.K_kms, r.e)
        mtic = float(tg.loc[tic, "mass"])
        rows.append(dict(
            tic=tic, model=model, P_d=float(r.P), e=float(r.e), K_kms=float(r.K_kms),
            chi2=float(r.chi2), mass_function_msun=float(f),
            M_inner_assumed=mtic, m_companion_min_msun=float(solve_m2(f, mtic)),
            m_for_M1=solve_m2(f, 1.0), m_for_M2=solve_m2(f, 2.0),
        ))
pd.DataFrame(rows).to_csv(TEAM / "two_bodies_mass.csv", index=False)

# For the lowest-chi2 tied two-orbit candidates (diagnostic only):
for tic in ["130734172", "380393525", "351246771"]:
    r = tied[(tied.tic.astype(str) == tic) & (tied.model == "M2_quad") & (tied.sign == -1)]
    if len(r):
        ps = r[["P", "e", "K_kms"]].to_numpy(float)
        for P, e, K in ps:
            f = mass_function(P, K, e)
            if np.isfinite(f) and f < 100:
                print("TIC", tic, "M2_quad sign- orbit P", round(P, 1), "e", round(e, 3),
                      "f", round(f, 4), "m2(M=1)", round(solve_m2(f, 1.0), 3))
            else:
                print("TIC", tic, "M2_quad sign- orbit", P, "nonphysical f", f)
