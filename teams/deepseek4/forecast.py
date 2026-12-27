import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.abspath('teams/deepseek4/pylibs'))
from astropy.time import Time
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')


def date(btjd):
    return Time(2457000 + btjd, format='jd', scale='tdb').utc.strftime('%Y-%m-%d %H:%M')


for tic in ['441738417', '170185718', '387107961', '176615103', '187261476', '430002604', '431878376']:
    r = info.loc[tic]
    P, Pe = r.outer_lap_d, r.outer_lap_err
    print('\nTIC', tic, 'P', P, '+-', Pe)
    for kind in ['a', 'b']:
        ep = r[f'lineup_{kind}_btjd']; ee = r[f'lineup_{kind}_err_d']
        # all lineups in 2027 UTC roughly BTJD 4405..4772
        for n in range(-5, 20):
            t = ep + n * P
            if 4390 < t < 4790:
                err = np.hypot(ee, abs(t - ep) / P * Pe)
                print('  kind%s n=%d BTJD %.2f +- %.1f  -> %s UTC' % (kind, n, t, err, date(t)))
