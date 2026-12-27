import pandas as pd, numpy as np
from scipy.signal import lombscargle

p = 'teams/deepseek3/cache/asassn_7035080_lc.csv'
lines = open(p, encoding='utf8').read().splitlines()
h = [i for i, l in enumerate(lines) if not l.startswith('#')][0]
df = pd.read_csv(p, skiprows=h)
q = df[(df.quality == 0) & (df.detected == 1) & np.isfinite(df.mag) & (df.mag > 0)
       & np.isfinite(df.mag_err) & (df.mag_err > 0)].copy()
q['t'] = q.bjd - 2455197.5
g = q[q.band == 'g'].copy()
g['dm'] = g.mag - g.groupby('camera').mag.transform('median')
# clip extreme positive points? keep
x = g.t.values
y = g.dm.values
# normalise
y = (y - y.mean()) / y.std()
freqs = np.linspace(1/600., 1/80., 20000)
pw = lombscargle(x, y, 2 * np.pi * freqs, normalize=True)
i = np.argmax(pw)
print('best period', 1 / freqs[i], 'power', pw[i])
# top peaks separated by more than 5%
idx = np.argsort(pw)[::-1]
sel = []
for j in idx:
    P = 1 / freqs[j]
    if all(abs(P - s) / s > 0.03 for s in sel):
        sel.append(P)
    if len(sel) >= 15:
        break
for s in sel:
    j = np.argmin(np.abs(1 / freqs - s))
    print('  P=%.2f d  power=%.4f' % (s, pw[j]))
