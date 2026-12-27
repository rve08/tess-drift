"""Time-local check: are the in-window plates fainter than nearby-in-time plates?"""
import numpy as np
import pandas as pd

CFG = {'A': dict(P0=583.5, T0=533.39, w=0.0231), 'B': dict(P0=240.44, T0=619.90, w=0.0146)}
for name in ['A', 'B']:
    d = pd.read_csv(f'teams/deepseek/plate_good_{name}_primary.csv')
    t = d.date_jd.values - 2457000.0
    m = d.magcal_magdep.values
    c = CFG[name]
    ph = ((t - c['T0']) / c['P0']) % 1.0
    cabin = (ph <= c['w']) | (ph >= 1 - c['w'])
    yr = (d.date_jd.values - 2415020.5) / 365.25 + 1900
    print('=' * 90)
    print(name, 'in-window', cabin.sum(), 'of', len(d), 'median baseline', np.median(m[~cabin]))
    for win in [365, 730, 1460]:
        # for each in-window point: local baseline = out-of-window points within +-win days
        diffs = []
        for i in np.where(cabin)[0]:
            near = (~cabin) & (np.abs(t - t[i]) <= win)
            if near.sum() >= 3:
                diffs.append((yr[i], m[i], m[near].mean(), m[i] - m[near].mean(), near.sum()))
        if diffs:
            a = np.array([x[3] for x in diffs])
            print('local +/-%d d: n_in=%d mean diff %.3f median %.3f, %d/%d positive' % (
                win, len(a), a.mean(), np.median(a), (a > 0).sum(), len(a)))
    # for A list the in-window points with local baseline
    if name == 'A':
        for i in np.where(cabin)[0]:
            near = (~cabin) & (np.abs(t - t[i]) <= 730)
            print('  yr %.2f mag %.3f  local mean(+-2yr, n=%d) %.3f  diff %.3f' % (
                yr[i], m[i], near.sum(), m[near].mean() if near.sum() else np.nan,
                m[i] - m[near].mean() if near.sum() else np.nan))
    # year-binned means all points, and in-window share
    bins = [1890, 1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 2000]
    d['yr'] = yr
    d['in'] = cabin
    print(d.groupby(pd.cut(d.yr, bins=bins), observed=True).agg(n=('yr', 'size'), mean=('magcal_magdep', 'mean'),
                                                                  inwin=('in', 'sum')).to_string())
