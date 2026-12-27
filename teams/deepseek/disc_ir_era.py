import numpy as np
import pandas as pd

v = pd.read_csv('teams/deepseek/disc_ir_visits.csv')
v['era'] = np.where(v.tables == 'NEOWISE', 'NEOWISE', 'WISE2010')
for k in ['A', 'B']:
    for b in ['W1', 'W2']:
        g = v[(v.target == k) & (v.band == b)]
        base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
        print('===', k, b, 'baseline by era')
        print(base.groupby('era').agg(n=('mag_wmean', 'size'), mean=('mag_wmean', 'mean'),
                                      median=('mag_wmean', 'median'), std=('mag_wmean', 'std')).to_string())
        print('base WISE visits:')
        print(base[base.era == 'WISE2010'][['visit', 'phase', 'mag_wmean', 'err_visit', 'in_narrow', 'in_wide']].to_string(index=False))
