"""Clock fit with the lap fixed to DeepSeek2's best speed lap."""
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
oc = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
md = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic")
sp = pd.read_csv(L.TEAM.parent / "deepseek2" / "speeds_nine.csv").set_index("tic")
EG = np.linspace(0, 0.85, 35)
PH = np.linspace(0, 2 * np.pi, 72, endpoint=False)
rows = []
for tic in TICS:
    g = oc[oc.tic == tic].sort_values("t_centre").reset_index(drop=True)
    t = g.t_centre.values.astype(float); y = g.delay_s.values.astype(float)
    sig = g.delay_err_s.values.astype(float); ist = (g.instrument.values == "TESS").astype(float)
    tmean = t.mean(); Ps = float(sp.loc[tic, "P"])
    best = None
    for e in EG:
        for ph in PH:
            c2, co = O.orbit_chi2_fixed(t, y, sig, ist, Ps, e, ph)
            if best is None or c2 < best[0]:
                best = (c2, e, ph)
    # convert phi to Tperi nearest median time
    c2, e, ph = best
    tperi = tmean - ph * Ps / (2 * np.pi)
    tperi_near = tperi + np.round((np.median(t) - tperi) / Ps) * Ps
    rows.append(dict(tic=tic, P_speed=Ps, clock_fixedP_chi2=c2, clock_best_chi2=float(md.loc[tic, "chi2_orb"]),
                     dchi2=float(c2 - md.loc[tic, "chi2_orb"]), e_fixedP=float(e),
                     e_speed=float(sp.loc[tic, "e"]), Tperi_fixedP=float(tperi_near),
                     Tperi_speed=float(sp.loc[tic, "date_peri_btjd"]),
                     dT=float(((tperi_near - sp.loc[tic, "date_peri_btjd"] + Ps / 2) % Ps) - Ps / 2)))
    print(tic, "P", round(Ps, 1), "chi2 fixedP", round(c2, 1), "dchi2", round(c2 - md.loc[tic, "chi2_orb"], 1),
          "e", round(e, 3), "vs", round(sp.loc[tic, "e"], 3), "dTphase_d", round(rows[-1]["dT"], 0),
          flush=True)
pd.DataFrame(rows).to_csv(L.TEAM / "clock_nine_at_speedP.csv", index=False)
