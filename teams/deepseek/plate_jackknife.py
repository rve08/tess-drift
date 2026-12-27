import numpy as np
import pandas as pd

d = pd.read_csv('teams/deepseek/plate_good_A_primary.csv')
t = d.date_jd.values - 2457000.0
m = d.magcal_magdep.values
P0, T0, w = 583.5, 533.39, 0.0231
ph = ((t - T0) / P0) % 1.0
sel = (ph <= w) | (ph >= 1 - w)
yr = (d.date_jd.values - 2415020.5) / 365.25 + 1900


def S_for(mask_in):
    mi, mo = m[mask_in].mean(), m[~mask_in].mean()
    so = m[~mask_in].std(ddof=1)
    ni, no = mask_in.sum(), (~mask_in).sum()
    return (mi - mo) / (so * np.sqrt(1 / ni + 1 / no)), mi - mo, ni


print('nominal S, D, nin', S_for(sel))
for y in sorted(set(np.round(yr[sel], 1))):
    drop = sel & (np.round(yr, 1) != y)
    print('drop year', y, S_for(drop))
for i in np.where(sel)[0]:
    s2 = sel.copy(); s2[i] = False
    print('drop point yr %.2f mag %.2f ->' % (yr[i], m[i]), S_for(s2))
print('only early (<1935) in-window:', S_for(sel & (yr < 1935)))
print('only late (>=1935) in-window:', S_for(sel & (yr >= 1935)))
