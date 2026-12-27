"""ASAS-3 robustness variants for target A."""
import os

import numpy as np
import pandas as pd

from asas3_parse import parse, RA, DEC
from plate_vec import CFG, WINDOWS, canonical_check

TEAM = 'teams/deepseek'
blocks = parse(os.path.join(TEAM, 'cache/old_plates/asas3_A_lightcurve.txt'))


def df_of(b, magcol='MAG_0', errcol='MER_0'):
    d = pd.DataFrame([ln.split() for ln in b['rows']], columns=b['columns'])
    for c in d.columns:
        if c != 'GRADE':
            d[c] = pd.to_numeric(d[c], errors='coerce')
    meta = b['meta']
    d['desig'] = meta.get('desig')
    ra = float(meta['ra'].split()[0]) * 15
    dec = float(meta['dec'].split()[0])
    d['sep_arcsec'] = np.hypot((ra - RA) * np.cos(np.radians(DEC)), dec - DEC) * 3600
    d['ra_deg'] = ra
    d['dec_deg'] = dec
    return d


allb = [df_of(b) for b in blocks]
for d in allb:
    print(d.desig.iloc[0], 'sep %.1f' % d.sep_arcsec.iloc[0], len(d))
# all datasets within 10 arcsec (same star, different ASAS fields)
near = [d for d in allb if d.sep_arcsec.iloc[0] < 10]
print('near datasets:', [(d.desig.iloc[0], round(d.sep_arcsec.iloc[0], 1), len(d)) for d in near])


def good(d, magcol='MAG_0', errcol='MER_0'):
    return (d.GRADE.isin(['A', 'B']) & (d[magcol] != 29.999) & np.isfinite(d[magcol]) &
            np.isfinite(d[errcol]) & (d[errcol] > 0) & np.isfinite(d.HJD))


def run(d, tag, magcol='MAG_0', errcol='MER_0'):
    g = d[good(d, magcol, errcol)].copy()
    t = g.HJD.values - 7000.0
    m = g[magcol].values
    res, sw = canonical_check(t, m, 'A', 'narrow', WINDOWS['A']['narrow'], CFG['A'], nwrong=1000,
                              seed=777, tag=tag)
    print(tag, 'N', len(g), 'Sobs %.2f dP %.2f D %.3f nin %d p %.4f pnom %.4f' % (
        res['S_obs'], res['dP_best'], res['D_best'], res['n_in_best'], res['p'], res['p_nom']))
    return res


res = []
res.append(run(pd.concat([d for d in allb if d.desig.iloc[0] == '100246-5218.1'], ignore_index=True),
               'nearest-ID'))
res.append(run(pd.concat(near, ignore_index=True), 'all<10arcsec'))
prim = pd.concat([d for d in allb if d.desig.iloc[0] == '100246-5218.1'], ignore_index=True)
g = prim[good(prim)].copy()
med = np.median(g.MAG_0.values); mad = 1.4826 * np.median(np.abs(g.MAG_0.values - med))
res.append(run(g[np.abs(g.MAG_0.values - med) <= 5 * mad], 'clip5MAD'))
res.append(run(prim, 'MAG_1', 'MAG_1', 'MER_1'))
res.append(run(prim, 'MAG_2', 'MAG_2', 'MER_2'))
pd.DataFrame(res).to_csv(os.path.join(TEAM, 'asas3_variants.csv'), index=False)
