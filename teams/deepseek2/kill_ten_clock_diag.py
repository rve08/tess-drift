"""Diagnostic for the 51172131 TESS clock after the linear phase-drift baseline."""
import numpy as np

import kill_ten_clock as kc

tic = "51172131"
P = kc.PINS[tic]
t, y, s = kc.tess_arrays(tic)
Xb, cb, sder, resid = kc.base_design(t, y, P, kc.TESS_H, s)
Q = kc.qr_orth(Xb)
periods = kc.periods_for(t.max() - t.min())
gain = kc.scan_gain(t, resid, sder, Q, periods)
chi2red = (resid @ resid) / (len(t) - Xb.shape[1])
order = np.argsort(gain)[::-1]
print("chi2red", chi2red, "top periods:")
for i in order[:12]:
    print("  %.2f d  gain %.6g  gain/chi2red %.1f" % (periods[i], gain[i], gain[i] / chi2red))
# gain at the speed period
for pp in (309.97, 310.0, 359.31, 321.53):
    g = kc.scan_gain(t, resid, sder, Q, np.array([pp]))[0]
    print("gain at P=%.2f: %.6g  (xchi2red %.1f)" % (pp, g, g / chi2red))

# per-chunk shifts relative to the baseline+linear-drift model
lab = np.zeros(len(t), int); k = 0
for sec in sorted(set(s)):
    idx = np.where(s == sec)[0]
    for part in np.array_split(idx, 4):
        lab[part] = k; k += 1
D = np.column_stack([Xb] + [(-sder * (lab == i)) for i in range(k)])
cf, *_ = np.linalg.lstsq(D, y, rcond=None)
res = y - D @ cf
chi2red2 = (res @ res) / (len(y) - D.shape[1])
cov = np.linalg.pinv(D.T @ D) * chi2red2
print("\nchunk shifts (after base + linear drift):")
for i in range(k):
    m = lab == i
    print(i, "sec", int(s[m][0]), "t %.1f" % t[m].mean(),
          "shift_s %.1f +- %.1f" % (cf[Xb.shape[1] + i] * P * 86400,
                                     np.sqrt(cov[Xb.shape[1] + i, Xb.shape[1] + i]) * P * 86400),
          "n", m.sum())
# compare with the best sinusoid fit at best P
Pb = periods[order[0]]
c = np.cos(2 * np.pi * t / Pb); sn = np.sin(2 * np.pi * t / Pb)
G = np.column_stack([sder * c, sder * sn]); G = G - Q @ (Q.T @ G)
coef2, *_ = np.linalg.lstsq(G, resid, rcond=None)
print("\nbest P", Pb, "amp_sec", np.hypot(*coef2) * P * 86400)
for i in range(k):
    m = lab == i
    tm = t[m].mean()
    print("  chunk", i, "wave value s", (coef2[0] * np.cos(2 * np.pi * tm / Pb) + coef2[1] * np.sin(2 * np.pi * tm / Pb)) * P * 86400)
