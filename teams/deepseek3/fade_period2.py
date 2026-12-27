import numpy as np, pandas as pd

# event midpoints from the per-camera cluster summary (deep points, dm>0.12)
rows = [
 # source, t, (midpoint of deep points)
 ('V bc', 2420.94), ('V bc', 3145.49),
 ('g bC', 3625.79), ('g bC', 3864.03), ('g bC', 4345.91),
 ('g bC', 5068.35), ('g bs', 5785.19), ('g bC+bs', 6031.53),
]
t = np.array([r[1] for r in rows])
P0 = 240.62
n = np.round((t - t[0]) / P0).astype(int)
print('cycles', n)
A = np.vstack([np.ones(len(t)), n]).T
coef, *_ = np.linalg.lstsq(A, t, rcond=None)
res = t - A @ coef
print('fit: T0=%.2f  P=%.3f  rms=%.2f' % (coef[0], coef[1], np.sqrt(np.mean(res**2))))
print('resid', np.round(res, 2))
# errors assuming rms
s2 = np.sum(res**2) / (len(t) - 2)
cov = s2 * np.linalg.inv(A.T @ A)
print('sigma_P (scatter):', np.sqrt(cov[1, 1]))
# leave-one-out
for i in range(len(t)):
    m = np.ones(len(t), bool); m[i] = False
    c, *_ = np.linalg.lstsq(A[m], t[m], rcond=None)
    print('without', rows[i], 'P=%.3f' % c[1])

# weighted version using DM weights not available; do weighted by 1/half-width? skip
# Add a possible systematic per-event 1 day, and quote block-bootstrap (resample residuals)
rng = np.random.default_rng(0)
bs = []
for _ in range(2000):
    t_sim = A @ coef + rng.choice(res, len(res), replace=True)
    c, *_ = np.linalg.lstsq(A, t_sim, rcond=None)
    bs.append(c[1])
print('block-bootstrap P: %.2f +- %.2f' % (np.mean(bs), np.std(bs)))
print('Gaia P: 241.2018 +- 1.1706 -> fade-minus-Gaia = %.2f +- %.2f' % (coef[1]-241.2018,
      np.hypot(np.sqrt(cov[1,1]), 1.1706)))
