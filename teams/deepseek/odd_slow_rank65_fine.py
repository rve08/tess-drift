import sys
sys.path.insert(0, r"teams/deepseek")
import numpy as np, pandas as pd
import odd_slow_lib as L
from odd_slow_recheck import dip_in_window, wrap
s = pd.read_csv(r"teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
d = pd.read_csv(r"teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("rank_all")
r = s.loc[65]; o = d.loc[65]
lc = L.load_star(int(r.tic), r.ra, r.dec)
t, y, sec = lc["t"], lc["y"], lc["sec"]
P = o.P_slow; sigma = o.sigma
cer = o.conj_other; sigd = max(o.date_err_d, .01 * P)
for sign, nm in [(1, "dip"), (-1, "bright")]:
    b = dip_in_window(t, y if sign == 1 else -y, sec, P, cer, 2 * sigd / P, sigma)
    print(nm, b)
# locate positive bump: scan anchored boxes across window
ph = (t / P) % 1
for cphase in np.arange(cer - 2 * sigd / P, cer + 2 * sigd / P, 0.005) % 1:
    ab = L.anchored_box(t, y, P, cphase, sigma=sigma, sign=-1.0, want_cycles=True)
    if ab["z"] >= 6:
        print("positive", round(float(cphase), 4), ab)
# data coverage & providers
print("prov", pd.Series(lc["prov"]).value_counts().to_dict())
print("sectors", sorted(set(lc["sec"].astype(int))))
# check quality? count in window and outliers
m = np.abs(wrap(ph - cer)) < 2 * sigd / P
print("n in window", m.sum(), "mean", y[m].mean(), "median", np.median(y[m]), "max", y[m].max(), "min", y[m].min())
# cluster positive points > +0.5% in window
mp = m & (y > 0.004)
print("positive pts >0.4%:", mp.sum())
with np.printoptions(precision=4, suppress=True):
    print(np.c_[t[mp], y[mp]][:40])
