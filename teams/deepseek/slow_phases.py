"""62-ds-b: precise two-eclipse phase separation from the dip times."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
s = pd.read_csv(TEAM / "slow_sample83.csv")
l = pd.read_csv(TEAM / "slow_laps.csv")
print("missing P_tess:")
print(l[l.P_tess.isna()].to_string(index=False))
for i, r in l.iterrows():
    if np.isfinite(r.P_tess):
        continue
    tid = int(r.tic)
    print(s[s.tic.astype(int) == tid].to_string(index=False))

pos = s.set_index(s.tic.astype(int))["dip_times_btjd"].to_dict()
rows = []
for i, r in l.iterrows():
    tid = int(r.tic)
    tt = np.array([float(x) for x in str(pos[tid]).split()])
    if not np.isfinite(r.P_tess):
        rows.append(dict(tic=tid, n0=0, n1=0, dphi=np.nan, both=False))
        continue
    P = float(r.P_tess); ph = ((tt - tt[0]) / P) % 1
    c = float(r.phase0)
    d0 = abs(((ph - c + .5) % 1) - .5)
    d1 = abs(((ph - (c + .5) + .5) % 1) - .5)
    a = ph[d0 <= d1]; b = ph[d0 > d1]

    def cmean(x):
        return (np.angle(np.exp(2j * np.pi * x).mean()) / (2 * np.pi)) % 1

    if len(a) >= 2 and len(b) >= 2:
        m0 = cmean(a); m1 = cmean(b); dphi = (m1 - m0) % 1
        rows.append(dict(tic=tid, n0=len(a), n1=len(b), dphi=dphi, both=True,
                         mean0=m0, mean1=m1))
    else:
        rows.append(dict(tic=tid, n0=len(a), n1=len(b), dphi=np.nan, both=False))
d = pd.DataFrame(rows)
d.to_csv(TEAM / "slow_phases.csv", index=False)
print("both eclipses:", int(d["both"].sum()), "of", len(d))
print(d.loc[d["both"], "dphi"].describe().to_string())
print(d.sort_values("dphi").head(8).to_string(index=False))
print(d.sort_values("dphi").tail(8).to_string(index=False))
