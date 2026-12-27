"""ASAS-3 test for the southern star A (rule_old_plates.md)."""
import os

import numpy as np
import pandas as pd

from asas3_parse import parse
from plate_vec import CFG, WINDOWS, canonical_check, S_grid

TEAM = 'teams/deepseek'
FN = os.path.join(TEAM, 'cache/old_plates/asas3_A_lightcurve.txt')
ASAS_ID = '100246-5218.1'

blocks = parse(FN)


def block_df(b):
    cols = b['columns']
    rows = [ln.split() for ln in b['rows']]
    d = pd.DataFrame(rows, columns=cols)
    for c in cols:
        if c not in ['GRADE']:
            d[c] = pd.to_numeric(d[c], errors='coerce')
    m = b['meta']
    d['desig'] = m.get('desig')
    d['ra_deg'] = float(m['ra'].split()[0]) * 15
    d['dec_deg'] = float(m['dec'].split()[0])
    d['field_meta'] = m.get('dataset', '')
    return d


dfs = [block_df(b) for b in blocks]
for i, d in enumerate(dfs):
    good = (d.GRADE.isin(['A', 'B']) & (d.MAG_0 != 29.999) & np.isfinite(d.MAG_0) &
            np.isfinite(d.MER_0) & (d.MER_0 > 0) & np.isfinite(d.HJD))
    print(i, d.desig.iloc[0], 'rows', len(d), 'AB good', good.sum(),
          'median %.3f' % d.loc[good, 'MAG_0'].median() if good.any() else '',
          'std %.3f' % d.loc[good, 'MAG_0'].std() if good.any() else '',
          'grade', d.GRADE.value_counts().to_dict())

sel = [d for d in dfs if d.desig.iloc[0] == ASAS_ID]
print('selected blocks for', ASAS_ID, len(sel), [len(d) for d in sel])
d = pd.concat(sel, ignore_index=True)
good = (d.GRADE.isin(['A', 'B']) & (d.MAG_0 != 29.999) & np.isfinite(d.MAG_0) &
        np.isfinite(d.MER_0) & (d.MER_0 > 0) & np.isfinite(d.HJD))
d = d[good].copy()
d['btjd'] = d.HJD.values - 7000.0   # HJD-2450000 -> BTJD
t = d.btjd.values
m = d.MAG_0.values
print('combined good', len(d), 'time range', t.min(), t.max(),
      'years %.1f-%.1f' % ((t.min() + 2457000 - 2451545) / 365.25 + 2000, (t.max() + 2457000 - 2451545) / 365.25 + 2000))
print('median %.3f std %.3f MAD %.3f' % (np.median(m), m.std(ddof=1), 1.4826 * np.median(np.abs(m - np.median(m)))))
print('grades', d.GRADE.value_counts().to_dict())
print('mer median', d.MER_0.median())

res, sw = canonical_check(t, m, 'A', 'narrow', WINDOWS['A']['narrow'], CFG['A'], nwrong=1000, seed=24680)
print('ASAS3 primary:', res)
np.save(os.path.join(TEAM, 'cache/old_plates/asas3_wrongS.npy'), sw)
# 10,000 wrong laps
res2, sw2 = canonical_check(t, m, 'A', 'narrow', WINDOWS['A']['narrow'], CFG['A'], nwrong=10000, seed=13579)
print('ASAS3 highstat:', res2)
np.save(os.path.join(TEAM, 'cache/old_plates/asas3_wrongS_10000.npy'), sw2)

# phase fold summary at nominal
ph = ((t - CFG['A']['T0']) / CFG['A']['P0']) % 1.0
selw = (ph <= 0.0231) | (ph >= 1 - 0.0231)
print('nominal window n', selw.sum(), 'mean in %.3f out %.3f depth %.3f' % (m[selw].mean(), m[~selw].mean(), m[selw].mean() - m[~selw].mean()))
print('std out %.3f' % m[~selw].std(ddof=1))
d['phase'] = ph
d.to_csv(os.path.join(TEAM, 'asas3_A_good.csv'), index=False)
print(d[['btjd', 'phase', 'MAG_0', 'MER_0', 'GRADE']].sort_values('phase').head(30).to_string(index=False))
print('... window points:')
print(d[selw][['btjd', 'phase', 'MAG_0', 'MER_0', 'GRADE']].sort_values('phase').to_string(index=False))
