"""62-ds-b: phases and two-eclipse separation at Gaia's slow lap (addendum rule)."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
s = pd.read_csv(TEAM / "slow_sample83.csv")
rows = []
for i, r in s.iterrows():
    t = np.array([float(x) for x in str(r.dip_times_btjd).split()])
    P = float(r.gaia_lap_d)
    n = len(t)
    if n < 2:
        rows.append(dict(tic=int(r.tic), n_dips=n, P_adopt=P, one_phase=np.nan, both_phase=np.nan,
                         dphi=np.nan, ecosw=np.nan, scat1=np.nan, n0=0, n1=0))
        continue
    ph = ((t - t[0]) / P) % 1.0
    o = np.argsort(ph); ps = ph[o]
    gaps = np.diff(np.r_[ps, ps[0] + 1.0])
    # two largest gaps -> cut into two clusters (on the circle)
    gs = np.argsort(gaps)[-2:]
    # use cuts: cluster groups are contiguous arcs after the two cuts
    cuts = np.sort(gs)
    # build group labels by going around sorted order starting just after cut1 to cut2 etc
    # simpler: use cut indices in sorted array; rotate so first gap is at end
    i1, i2 = cuts[0], cuts[1]   # gap i is between sorted i and i+1
    # members between i1+1 .. i2 and i2+1 .. i1 (wrapped)
    idxA = np.arange(i1 + 1, i2 + 1) % n
    idxB = np.arange(i2 + 1, i1 + 1 + n) % n
    A = ps[idxA]; B = ps[idxB]
    if len(A) == 0 or len(B) == 0:
        continue
    def cmean(x):
        return (np.angle(np.exp(2j * np.pi * x).mean()) / (2 * np.pi)) % 1
    def scat(x):
        z = np.abs(np.exp(2j * np.pi * x).mean())
        return np.sqrt(max(0.0, -2 * np.log(max(z, 1e-12)))) / (2 * np.pi)
    mA, mB = cmean(A), cmean(B)
    d = (mB - mA) % 1.0
    if d > 0.5:
        d = 1.0 - d
    both = bool(d > 0.08 and len(A) >= 1 and len(B) >= 1 and n >= 2)
    # Only trust "two eclipses" if both clusters contain at least 1 and d not tiny.
    if n == 2:
        both = bool(d > 0.08)
    rows.append(dict(tic=int(r.tic), n_dips=n, P_adopt=P, one_phase=not both, both_phase=both,
                     dphi=(d if both else 0.0), ecosw=((np.pi / 2) * (d - 0.5) if both else np.nan),
                     scat1=max(scat(A), scat(B)), n0=len(A), n1=len(B),
                     phaseA=mA, phaseB=mB))
out = pd.DataFrame(rows)
out.to_csv(TEAM / "slow_phases2.csv", index=False)
print("both phases:", int(out.both_phase.sum()), "of", len(out))
print(out.loc[out.both_phase, "dphi"].describe().to_string())
print(out.loc[out.both_phase, "ecosw"].abs().describe().to_string())
print("large |ecosw|>0.05:", int((out.ecosw.abs() > 0.05).sum()))
print(out.sort_values("dphi", ascending=False).head(12).to_string(index=False))
