"""Small synthetic test of the ASAS-SN analysis functions (before real data)."""
import numpy as np
import pandas as pd

import giant_asassn_analysis as ga

rng = np.random.default_rng(1)
P, T, w = 299.1096473811832, 1066.9315845819356, 0.0594
t = np.sort(rng.uniform(1490, 4400, 3000))
ph = ((t - T) / P + 0.5) % 1 - 0.5
m = 13.0 + 0.2 * (np.abs(ph) <= w) + rng.normal(0, 0.03, len(t))
d = pd.DataFrame(dict(band="g", detected=1, mag=m, mag_err=np.full(len(t), 0.03),
                      bjd=t + 2457000.0,
                      camera=rng.choice(list("abcdefgh"), len(t)))).assign(t=t)
z = ga.get_band(d, "g")
ph2, iw, ow, res = ga.stats_for_band(z, P, T, w)
print("delta", res["delta"], "se", res["se"], "sn", res["sn"])
pl = ga.per_lap(z, ph2, P, T, w, 0.03, 2)
print("laps", len(pl), "faded", sum(r["faded"] for r in pl), [round(r["delta"], 3) for r in pl][:10])
pc = ga.per_camera(z, ph2, w, 2)
print("cameras", len(pc), [(r["camera"], round(r["sn"], 1)) for r in pc][:5])
trials, maxd, bestc = ga.wrong_lap(z.t.to_numpy(), z.mag.to_numpy(), P, T, w, n_trials=20, n_centres=20)
print("wrong", float(np.mean(maxd >= res["delta"])), np.median(maxd))
pr = ga.phase_rotation(z.t.to_numpy(), z.mag.to_numpy(), P, T, w, n_trials=20)
print("rot", float(np.mean(pr >= res["delta"])))
rh = ga.rhythm(z.t.to_numpy(), z.mag.to_numpy(), z.mag_err.to_numpy(), P, ow, 0.03)
print("rhythm keys", list(rh), rh.get("sin_at_P_out"))
print("OK")
