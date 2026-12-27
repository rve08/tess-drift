import numpy as np
import pandas as pd

v = pd.read_csv('teams/deepseek/disc_ir_visits.csv')
print(v.dtypes)
for k in ['A', 'B']:
    for b in ['W1', 'W2']:
        g = v[(v.target == k) & (v.band == b)]
        base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
        e = pd.to_numeric(base['err_eff']).values
        m = base['mag_wmean'].values
        w = 1.0 / e ** 2
        print(k, b, 'nbase', len(base), 'wmean %.5f' % (np.sum(w * m) / np.sum(w)),
              'err %.5f' % (1 / np.sqrt(np.sum(w))), 'median %.4f' % np.median(m),
              'std %.4f' % np.std(m, ddof=1), 's_sys %.4f' % base['s_sys'].iloc[0])
