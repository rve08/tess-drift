import numpy as np
import pandas as pd

pd.set_option('display.width', 250)
for name in ['A_primary', 'B_primary']:
    d = pd.read_csv('teams/deepseek/plate_good_' + name + '.csv')
    print('=' * 90)
    print(name, len(d))
    print(d.magcal_magdep.describe(percentiles=[.01, .05, .1, .25, .5, .75, .9, .95, .99]).to_string())
    print('mag histogram:')
    print(pd.cut(d.magcal_magdep, bins=np.arange(9, 17, 0.25)).value_counts().sort_index().to_string())
    print('very bright (<12):')
    print(d[d.magcal_magdep < 12][['date_jd', 'magcal_magdep', 'magcal_local_rms', 'aflags', 'series', 'plate_number']].to_string(index=False))
    print('time distribution (decade):')
    yr = (d.date_jd - 2415020.5) / 365.25 + 1900
    print(pd.cut(yr, bins=[1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1995]).value_counts().sort_index().to_string())
