"""Speed data at the clock's best P, e and periastron date."""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
spd = pd.read_csv("teams/deepseek2/speeds_nine.csv").set_index("tic")
md = pd.read_csv("teams/deepseek/clock_nine_models.csv").set_index("tic")
rows = []
for tic in TICS:
    d = pd.read_csv(f"teams/deepseek2/cache/speeds9/{tic}_RVS_SINGLE.csv")
    valid = d["rv_validity_flag"].astype(str).str.lower().isin(["true", "1", "t"])
    rv = pd.to_numeric(d["radial_velocity"], errors="coerce")
    er = pd.to_numeric(d["radial_velocity_error"], errors="coerce")
    m = valid & np.isfinite(rv) & np.isfinite(er) & (er > 0)
    t = d.loc[m, "obs_time_rv"].astype(float).values - 1802.5
    v = rv[m].values.astype(float); s = np.maximum(er[m].values.astype(float), 0.1)
    r = spd.loc[tic]; c = md.loc[tic]
    # clock values
    Pc, ec, Tc = float(c.P_out), float(c.e), float(c.t_peri_near)
    # evaluate speed chi2 at fixed clock P,e,date
    tref = float(r.tref_btjd)
    p0 = (Tc - tref) / Pc
    M = 2 * np.pi * ((t - tref) / Pc - p0)
    E = O.kepler_E(M, ec)
    den = 1 - ec * np.cos(E)
    D = np.column_stack([np.ones(len(t)), np.cos(E) / den, np.sin(E) / den])
    w = 1.0 / s
    co, *_ = np.linalg.lstsq(D * w[:, None], v * w, rcond=None)
    chi2_clock = float(np.sum(((v - D @ co) / s) ** 2))
    rows.append(dict(tic=int(tic), P_clock=Pc, e_clock=ec, Tperi_clock=Tc,
                     chi2_speed_best=float(r.chi2_orbit), chi2_speed_at_clock=chi2_clock,
                     dchi2_clock_vs_speedbest=chi2_clock - float(r.chi2_orbit)))
    print(tic, "speed chi2 best", round(float(r.chi2_orbit), 1), "at clock params", round(chi2_clock, 1),
          "dchi2", round(chi2_clock - float(r.chi2_orbit), 1), flush=True)
pd.DataFrame(rows).to_csv("teams/deepseek/clock_nine_speed_at_clock.csv", index=False)
