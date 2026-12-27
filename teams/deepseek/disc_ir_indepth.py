import numpy as np
import pandas as pd

pd.set_option('display.width', 300)
pd.set_option('display.max_columns', 40)
x = pd.read_csv('teams/deepseek/disc_ir_exposures.csv')
v = pd.read_csv('teams/deepseek/disc_ir_visits.csv')

for key, vis in [('A', 16), ('B', 22)]:
    print('=' * 80)
    print('target', key, 'in-fade visit', vis)
    print(v[(v.target == key) & (v.visit == vis)][
        ['band', 'visit', 'n', 'btjd_min', 'btjd_max', 'mag_wmean', 'err_formal', 'err_visit',
         'mag_median', 'scatter', 'phase', 'tables']].to_string(index=False))
    g = x[(x.target == key)]
    # exposures belonging to that visit: recompute visit assignment is not stored; use time window
    vv = v[(v.target == key) & (v.visit == vis)]
    lo = vv.btjd_min.min() - 0.01
    hi = vv.btjd_max.max() + 0.01
    gg = g[(g.mjd - 56999.5 >= lo) & (g.mjd - 56999.5 <= hi)]
    print('exposures in visit window:', len(gg))
    print(gg[['band', 'table', 'mjd', 'mag', 'mag_err', 'ph', 'cc', 'moon', 'qual_frame',
              'qi_fact', 'saa_sep', 'sat', 'rchi2', 'snr', 'nb', 'scan_id', 'frame_num', 'src']].to_string(index=False))
    print('\nall exposures in the window incl. low quality (not only kept):')
    xa = pd.read_csv('teams/deepseek/disc_ir_exposures_all.csv')
    allg = xa[(xa.target == key) & (xa.mjd - 56999.5 >= lo) & (xa.mjd - 56999.5 <= hi)]
    print(allg[['band', 'table', 'mjd', 'mag', 'mag_err', 'ph', 'cc', 'moon', 'qual_frame', 'qi_fact',
                'saa_sep', 'sat', 'rchi2', 'snr', 'keep_primary']].sort_values(['band', 'mjd']).to_string(index=False))
