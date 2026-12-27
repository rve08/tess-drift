"""Own GR + tidal/rotational apsidal-motion budget for the ten other stars.

Tidal term (paper Eqs. 8-10, Baroch et al. 2021 form):
  omega_dot_CL = 360 * sum_i k_i (c_i^rot + c_i^tid)  [deg/cycle]
  c_i^rot = r_i^5/(1-e^2)^2 (1 + M_j/M_i)   (synchronous, Omega_i=Omega_orb)
  c_i^tid = 15 r_i^5 (M_j/M_i) (1+1.5e^2+0.125e^4)/(1-e^2)^5
r_i = R_i/a.  R1+R2 from eclipse widths: pi * mean(width_phase) at the 5%
depth level (also 20% = low and 1% = high).  Split: equal radius (central),
and the depth-ratio split sqrt(d_s/d_p) for a range.  k2 from the published
Claret & Gimenez (1993) range quoted in the paper: 0.001-0.013 (central
0.005), NOT the paper's fixed 0.01.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "other_planets"

TICS = [274182408, 396170777, 56023695, 61656788, 252497283,
        196989952, 343127696, 64366964, 286310830, 399127035]

# mass choices: (M1, M2, note)
MASS = {
    274182408: (1.746, 1.155, "Gaia nss_masses; 1.64-1.78 / 1.13-1.18"),
    396170777: (1.19, 0.92, "TIC mass 1.19; m2 from K=63.7 km/s, e=.083 mass function"),
    56023695: (18.8, 8.2, "own RVS K=97.4 km/s (all flags invalid), Gaia EB q=.435; paper implied Mtot~4.7"),
    61656788: (1.598, 1.20, "Gaia nss_masses m1; m2 from K=80.4, e=.176 mass function"),
    252497283: (1.356, 1.00, "Gaia nss_masses m1; m2 from K=72.2, e=.219 mass function"),
    196989952: (1.80, 1.80, "TIC mass 1.8 each (equal assumed); weak K=9.5 would imply a small/tidally stronger secondary"),
    343127696: (2.6, 1.08, "M1 assumed from Gaia EB Teff 12050 K, q=.4166"),
    64366964: (2.61, 1.03, "Gaia nss_masses m1 2.03-2.70; q=.3928"),
    286310830: (1.609, 1.602, "Gaia nss_masses"),
    399127035: (1.248, 0.72, "Gaia nss_masses m2 .612-.833"),
}


def GR(Mtot, e, P):
    return 5.447127276e-4 * (Mtot / P) ** (2 / 3) / (1 - e * e) * 1000  # 1e-3 deg/cycle


def CL(M1, M2, r1, r2, e, k1, k2):
    rot = tid = 0.0
    for ri, Mi, Mj, ki in ((r1, M1, M2, k1), (r2, M2, M1, k2)):
        rot += ki * ri ** 5 / (1 - e * e) ** 2 * (1 + Mj / Mi)
        tid += ki * 15 * ri ** 5 * (Mj / Mi) * (1 + 1.5 * e * e + 0.125 * e ** 4) / (1 - e * e) ** 5
    return 360 * (rot + tid) * 1000


def main():
    tr = pd.read_csv(OUT / "other_turning_own.csv")
    w = pd.read_csv(OUT / "planet_template_widths.csv")
    P = {274182408: 6.554, 396170777: 6.5656, 56023695: 8.177, 61656788: 4.3028,
         252497283: 5.0403, 196989952: 7.281, 343127696: 4.672, 64366964: 4.459,
         286310830: 8.3687, 399127035: 5.448}
    rows = []
    for tic in TICS:
        M1, M2, note = MASS[tic]
        q = w[(w.tic == tic) & (w.kind == "clean")]
        piv = q.pivot_table(index="frac", columns="type", values="width_days")
        depth = q[q.frac == 0.05].set_index("type").depth
        rs = {}
        for fr, tag in ((0.20, "lo"), (0.05, "mid"), (0.01, "hi")):
            rs[tag] = np.pi * (piv.loc[fr, "p"] + piv.loc[fr, "s"]) / 2 / P[tic]
        ratio = np.sqrt(depth["s"] / depth["p"]) if depth["p"] > 0 and depth["s"] > 0 else 1.0
        rr = ratio if np.isfinite(ratio) and 0.2 < ratio < 5 else 1.0
        for _, t in tr[(tr.tic == tic) & (tr.kind == "clean")].iterrows():
            e = float(t.e)
            gr = GR(M1 + M2, e, P[tic])
            m = t["stretch"]
            # central budget: equal radii 5% width, k=.005
            clmid = CL(M1, M2, rs["mid"] / 2, rs["mid"] / 2, e, .005, .005)
            # generous high budget: k=.013, 1% width, best of equal/depth-ratio split
            clh1 = CL(M1, M2, rs["hi"] / 2, rs["hi"] / 2, e, .013, .013)
            r1 = rs["hi"] / (1 + rr); r2 = rs["hi"] - r1
            clh2 = CL(M1, M2, r1, r2, e, .013, .013)
            clhi = max(clh1, clh2)
            cllo = CL(M1, M2, rs["lo"] / 2, rs["lo"] / 2, e, .001, .001)
            turn = float(t.turning_1e3); terr = float(t.turning_err_1e3)
            rows.append(dict(tic=tic, stretch=m, es=float(t.es), e=e,
                             turning_1e3=turn, turning_err_1e3=terr,
                             GR_1e3=gr, CL_mid_1e3=clmid, CL_high_1e3=clhi,
                             CL_low_1e3=cllo,
                             budget_mid=gr + clmid, budget_high=gr + clhi,
                             excess_sigma_mid=(turn - (gr + clmid)) / terr if terr else np.nan,
                             excess_sigma_high=(turn - (gr + clhi)) / terr if terr else np.nan,
                             k2_needed_mid=0.005 * max(0.0, (turn - gr)) / clmid if clmid > 0 else np.nan,
                             rsum_lo=rs["lo"], rsum_mid=rs["mid"], rsum_hi=rs["hi"],
                             ratio_depth=rr, M1=M1, M2=M2, mass_note=note))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "other_budget.csv", index=False)
    pd.set_option("display.width", 400)
    show = out[out.stretch.isin(["width05", "rv", "nss_SB1", "nss_SB2",
                                 "nss_EclipsingBinary", "nss_EclipsingSpectroSB1"])]
    print(show[["tic", "stretch", "es", "e", "turning_1e3", "turning_err_1e3",
                "GR_1e3", "CL_mid_1e3", "CL_high_1e3", "budget_mid", "excess_sigma_mid",
                "excess_sigma_high", "k2_needed_mid"]].round(2).to_string(index=False))
    print("\ncentral width05 summary:")
    c = out[out.stretch == "width05"]
    print(c[["tic", "turning_1e3", "turning_err_1e3", "GR_1e3", "CL_mid_1e3",
             "CL_high_1e3", "excess_sigma_mid", "excess_sigma_high", "k2_needed_mid",
             "rsum_mid", "rsum_hi"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
