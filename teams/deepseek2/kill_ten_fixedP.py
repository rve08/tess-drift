"""Post-hoc compatibility check: what does my position fit say at claude2's lap?

For each star, evaluate the best orbit chi2 at fixed P (e and p0 optimised on
a grid) for (a) claude2's claimed lap_d and (b) my own best positions P.
Reports chi2_Q - chi2_orbit(P).
"""
import numpy as np
import pandas as pd

import speeds9_positions as sp

TEAM = __import__("pathlib").Path(__file__).resolve().parent
sp.CACHE = TEAM / "cache" / "kill_ten"
CC = TEAM.parent / "claude" / "chat2" / "data" / "next_hidden_2.csv"
c = pd.read_csv(CC)
c = c[c.tic.notna()]; c["tic"] = c.tic.astype("int64")
claim = dict(zip(c.tic.astype(str), c.lap_d))
mine = pd.read_csv(TEAM / "kill_ten_positions.csv", dtype={"tic": str}).set_index("tic")
rows = []
EG = np.linspace(0.02, 0.895, 25)
P0 = np.arange(24) / 24.0
for tic in ["51172131", "272082148", "263306118", "450338244", "63219967", "383190695",
            "419472072", "24077360", "288549085", "243569925", "26271720"]:
    AF = sp.AstroFit(sp.load_astro(tic))
    w = AF.w
    Pc = float(claim[tic]); Pm = float(mine.loc[tic, "P"])
    def best_at(P):
        b = 1e99; be = bp = np.nan
        for e in EG:
            for p0 in P0:
                v, _ = AF.orbit_chi2(w, P, e, p0)
                if v < b:
                    b, be, bp = v, e, p0
        return b, be, bp
    bc, ec, pc0 = best_at(Pc)
    bm, em, p0m = best_at(Pm)
    chiQ = mine.loc[tic, "chi2_par"]
    rows.append(dict(tic=tic, claim_P=Pc, my_pos_P=Pm,
                     chi2Q=float(chiQ), chi2_at_claim=float(bc), e_claim=float(ec), p0_claim=float(pc0),
                     dchi2_claim=float(chiQ - bc), chi2_at_mine=float(bm), e_mine=float(em),
                     dchi2_mine=float(chiQ - bm), saved_dchi2=float(mine.loc[tic, "dchi2_par"])))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(TEAM / "kill_ten_fixedP.csv", index=False)
