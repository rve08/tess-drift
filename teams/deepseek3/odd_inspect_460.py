import pandas as pd
import numpy as np

L = pd.read_csv("teams/claude/chat2/long_eclipses.csv", dtype={"gaia_dr4": str, "tic": str})
L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
r = L[L.tic_s == "460592200"].iloc[0]
print("lap", r.lap_d, "T0", r.eclipse_btjd, "ph2", r.second_phase)
R = pd.read_csv("teams/deepseek3/odd_tess_events.csv", dtype={"tic_s": str})
ev = R[R.tic_s == "460592200"]
print(ev[["sector", "date", "t0_fit", "T14_d", "depth_fit", "chi2red"]].to_string())
for _, q in ev.iterrows():
    print("phase t0fit", ((q.t0_fit - r.eclipse_btjd) / r.lap_d) % 1, "phase date", ((q.date - r.eclipse_btjd) / r.lap_d) % 1)
E = pd.read_csv("teams/deepseek3/odd_extra_dips.csv", dtype={"tic_s": str})
print("extra:")
print(E[E.tic_s == "460592200"].to_string())
