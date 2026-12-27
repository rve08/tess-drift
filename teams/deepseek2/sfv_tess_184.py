import numpy as np, pandas as pd
from scipy.stats import trim_mean
import sfv_lib as L
import sfv_followup_tess as F

tic = 184312567
t, m, sec = F.build_lightcurve(tic)
r, orow = F.get_orbit(tic)
rng = np.random.default_rng(20261226)
P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
inw = np.abs(t - tc) < 2 * sig + 0.5

# pair phase distribution in-window vs out
ph = ((t - Tp) / float(r.pair_lap_d)) % 1.0
print('inw', inw.sum(), 'pair phase mean/hist')
print('in-window pair-phase hist', np.histogram(ph[inw], 12, range=(0, 1))[0])
print('all pair-phase hist', np.histogram(ph, 12, range=(0, 1))[0])

for nh in [4, 8, 12, 20]:
    # custom fit with nh harmonics (weighted/unweighted), clip 3 MAD twice
    X = np.column_stack([np.ones(len(t)), (t - t.mean()) / 1000] +
                        [f(2 * np.pi * k * ph) for k in range(1, nh + 1) for f in (np.cos, np.sin)])
    keep = np.ones(len(t), bool)
    for _ in range(2):
        coef, *_ = np.linalg.lstsq(X[keep], m[keep], rcond=None)
        res = m - X @ coef
        mad = 1.4826 * np.median(np.abs(res[keep] - np.median(res[keep])))
        keep = np.abs(res) < 3 * max(mad, 0.002)
    s = max(1.4826 * np.median(np.abs(res - np.median(res))), 0.001)
    kk = np.abs(res - np.median(res)) < 5 * s
    ki = inw & kk; ko = (~inw) & kk
    print('nh', nh, 's', round(s, 4), 'clip_diff', round(float(res[ki].mean() - res[ko].mean()), 5),
          'med_diff', round(float(np.median(res[inw]) - np.median(res[~inw])), 5),
          'T_clip', round(float((res[ki].mean() - res[ko].mean()) / (s * np.sqrt(1 / ki.sum() + 1 / ko.sum()))), 2))

# simple no pair subtraction: subtract per-sector median only (m already per-sector median 0)
res2 = m - np.median(m)
s2 = 1.4826 * np.median(np.abs(res2 - np.median(res2)))
print('no pair model: s', round(s2, 4), 'med_diff', round(float(np.median(res2[inw]) - np.median(res2[~inw])), 5),
      'mean_diff', round(float(res2[inw].mean() - res2[~inw].mean()), 5))

# raw light curve around the conjunctions: print medians by 2-day bins near the covered window
for uc in np.unique(np.round(tc[inw], 1)):
    print('conj tc', uc)
    k = np.abs(t - uc) < 60
    bins = np.arange(uc - 60, uc + 60, 4)
    for a in bins:
        j = k & (t >= a) & (t < a + 4)
        if j.sum() > 10:
            print('  %7.1f n %4d med %+.4f mean %+.4f' % (a, j.sum(), np.median(res2[j]), res2[j].mean()))
