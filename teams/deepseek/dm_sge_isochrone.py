"""62-ds-a: do the three stars lie on one MIST isochrone for their masses/radii?"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "dm_sge"
FILES = {0.0: "MIST_iso_6b2fc998a83e5.iso",
         -0.3: "MIST_iso_feh-0.3.iso",
         -0.5: "MIST_iso_feh-0.5.iso"}
# observed (own): A = hotter/larger star (light-curve primary), B = secondary
MA, MAs, RA, RAs = 2.088, 0.093, 1.68, 0.045
MB, MBs, RB, RBs = 1.696, 0.085, 1.55, 0.06
MC, MCs, RC_own, RCs = 1.10, 0.15, 0.95, 0.09
RC_cl2 = 1.25


def load(p):
    hdr = [x.strip() for x in [l for l in open(p) if l.startswith("#") and "EEP" in l and "log10_isochrone_age" in l][0].lstrip("#").split()]
    d = pd.read_csv(p, comment="#", sep=r"\s+", header=None, names=hdr)
    d["R"] = 10**d.log_R
    d["Teff"] = 10**d.log_Teff
    return d


def r_at(d, age, M, tol=0.05):
    z = d[d["log10_isochrone_age_yr"].round(2) == round(age, 2)]
    q = z[abs(z.star_mass - M) < tol]
    if len(q) == 0:
        return np.nan
    # main-sequence choice = smallest radius among points of this mass
    return float(q.R.min())


if __name__ == "__main__":
    rows = []
    for feh, fn in FILES.items():
        d = load(CACHE / fn)
        ages = sorted(d["log10_isochrone_age_yr"].round(2).unique())
        for age in ages:
            rA = r_at(d, age, MA); rB = r_at(d, age, MB); rC = r_at(d, age, MC)
            # chi2 using A and B radii; C for two candidate radii
            chiAB = ((rA - RA) / RAs)**2 + ((rB - RB) / RBs)**2 if np.isfinite(rA) and np.isfinite(rB) else np.nan
            chiAB_own = chiAB + ((rC - RC_own) / RCs)**2 if np.isfinite(rC) else np.nan
            chiAB_cl2 = chiAB + ((rC - RC_cl2) / RCs)**2 if np.isfinite(rC) else np.nan
            rows.append(dict(feh=feh, logage=age, R_A=rA, R_B=rB, R_C=rC,
                             chi_AB=chiAB, chi_ABC_own=chiAB_own, chi_ABC_cl2=chiAB_cl2))
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "dm_sge_isochrone.csv", index=False)
    print(out.round(2).to_string(index=False))
    print("\nBest (R_A,R_B only):")
    print(out.loc[out.chi_AB.idxmin()].round(2).to_dict())
    print("Best (with own R_C=0.95):")
    print(out.loc[out.chi_ABC_own.idxmin()].round(2).to_dict())
    print("Best (with claude2 R_C=1.25):")
    print(out.loc[out.chi_ABC_cl2.idxmin()].round(2).to_dict())
