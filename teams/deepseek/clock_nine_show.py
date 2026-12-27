import pandas as pd, numpy as np
d = pd.read_csv('teams/deepseek/clock_nine_oc.csv')
print('nan errors', d.delay_err_s.isna().sum(), 'n', len(d))
for tic, g in d.groupby('tic'):
    g = g.sort_values('t_centre')
    print('\n===', tic, 'N', len(g), 'range', round(g.delay_s.min()), round(g.delay_s.max()),
          'errmax', round(g.delay_err_s.max(), 1))
    print(' '.join(f"{r.instrument[0]}{r.band}:{r.t_centre:.0f}:{r.delay_s:.0f}+-{r.delay_err_s:.0f}" for r in g.itertuples()))
