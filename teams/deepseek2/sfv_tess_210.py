import numpy as np, pandas as pd
import sfv_lib as L
import sfv_followup_tess as F

tic = 210325050
t, m, sec = F.build_lightcurve(tic)
r, orow = F.get_orbit(tic)
rng = np.random.default_rng(20261226)
P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
print('P', P, 'pairP', r.pair_lap_d, 'sigma med', np.median(sig))
print('unique tc', np.unique(np.round(tc, 1))[:30])
print('u at 4082.8 approx:')
k = np.abs(t - 4082.8) < 0.01
print(u[k][:5], tc[k][:5], sig[k][:5])

# window points
k = np.abs(t - 4082.8) < 0.5
print('n in narrow', k.sum(), 'sectors', np.unique(sec[k]))
# pair phase distribution there
ph = ((t - Tp) / float(r.pair_lap_d)) % 1.0
print('pair phase hist narrow:', np.histogram(ph[k], 20, range=(0, 1))[0])
print('pair phase hist all sec100:', np.histogram(ph[sec == 100], 20, range=(0, 1))[0])
print('u range here', u[k].min(), u[k].max(), 'tc range', tc[k].min(), tc[k].max())
print('raw mag mean in window', m[k].mean(), 'median', np.median(m[k]), 'all', m.mean(), 'median all', np.median(m))
print('sec100 time', t[sec == 100].min(), t[sec == 100].max(), 'n', (sec == 100).sum())
print('sec101 time', t[sec == 101].min(), t[sec == 101].max(), 'n', (sec == 101).sum())

# residuals after pair model; print around the window in 0.05d bins
phi = ((t - Tp) / float(r.pair_lap_d)) % 1.0
res, s, nk = L.fit_resid(t, m, phi, None)
print('s', s)
for a in np.arange(4078, 4088, 0.25):
    j = (t >= a) & (t < a + 0.25)
    if j.sum():
        print('%.2f n %4d med %+.4f mean %+.4f min %+.4f max %+.4f' % (a, j.sum(), np.median(res[j]), res[j].mean(), res[j].min(), res[j].max()))
# Is the dip also present in SAP flux? look at raw detrended QLP mag around
# Print point-level a few
print('sample points in window:')
for j in np.where(k)[0][::40][:12]:
    print('  t %.4f m %.4f res %.4f pairphase %.3f' % (t[j], m[j], res[j], ph[j]))
# Compare same pair phases outside window: select points with pair phase within range of in-window range?
lo, hi = ph[k].min(), ph[k].max()
print('narrow pair phase range', lo, hi)
# mean residual in narrow versus points at same pair phase range but outside narrow
kk = (ph > lo) & (ph < hi)
print('same pair-phase range: narrow mean', res[k].mean(), 'other mean', res[kk & ~k].mean(), 'n', k.sum(), (kk & ~k).sum())
# Try using more harmonics
for nh in [4, 8, 12, 20]:
    X = np.column_stack([np.ones(len(t)), (t - t.mean()) / 1000] +
                        [f(2 * np.pi * kk2 * phi) for kk2 in range(1, nh + 1) for f in (np.cos, np.sin)])
    keep = np.ones(len(t), bool)
    for _ in range(2):
        coef, *_ = np.linalg.lstsq(X[keep], m[keep], rcond=None)
        rr = m - X @ coef
        mad = 1.4826 * np.median(np.abs(rr[keep] - np.median(rr[keep])))
        keep = np.abs(rr) < 3 * max(mad, 0.002)
    ss = max(1.4826 * np.median(np.abs(rr - np.median(rr))), 0.001)
    print('nh', nh, 's', round(ss, 4), 'narrow mean', round(float(rr[k].mean()), 4),
          'narrow med', round(float(np.median(rr[k])), 4), 'all med', round(float(np.median(rr)), 4))
