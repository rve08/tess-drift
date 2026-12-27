import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
import odd_slow_lib as L
s = pd.read_csv(r"teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
d = pd.read_csv(r"teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("rank_all")
r = s.loc[7]; o = d.loc[7]
lc = L.load_star(int(r.tic), r.ra, r.dec)
t, y, sec = lc["t"], lc["y"], lc["sec"]
P = o.P_slow
print("P", P, "phase", o.s_phase, "W", o.W_full_bins)
center = o.s_phase * P + 162 * P
print("expected eclipse centre", center)
m = (t > center - 1) & (t < center + 1)
print("points within +-1d:", m.sum())
for i in np.where(m)[0][:30]:
    print(round(float(t[i]), 3), round(float(y[i]), 4), int(sec[i]))
tt = t[m]
print("t range", tt.min(), tt.max(), "maxgap", np.diff(np.sort(tt)).max())
# phase-binned around expected
for k in range(-4, 5):
    mm = np.abs(t - (center + k * 0.25)) < 0.1
    if mm.sum():
        print(k, round(float(center + k * 0.25), 2), mm.sum(), round(float(y[mm].mean() * 100), 3),
              round(float(y[mm].min() * 100), 2), round(float(y[mm].max() * 100), 2))
# also previous eclipse
center2 = (o.s_phase + 160) * P
m2 = np.abs(t - center2) < 0.4
print("cycle160 centre", center2, "n", m2.sum(), "mean%", round(float(y[m2].mean() * 100), 2), "min", round(float(y[m2].min() * 100), 2))
