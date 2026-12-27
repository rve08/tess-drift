"""Ephemeris-uncertainty and date check for the in-fade and near-fade WISE visits."""
import numpy as np
import pandas as pd
from astropy.time import Time

v = pd.read_csv('teams/deepseek/disc_ir_visits.csv')
EPH = {'A': dict(T0=533.39, P=583.64, sP=0.70, sT0=0.5),
       'B': dict(T0=619.90, P=240.452, sP=0.151, sT0=1.38)}

for key in ['A', 'B']:
    e = EPH[key]
    g = v[v.target == key].copy()
    dph = np.minimum(g.phase, 1 - g.phase) * e['P']  # days from centre (+-)
    days_signed = np.where(g.phase > 0.5, (g.phase - 1) * e['P'], g.phase * e['P'])
    ncycle = (g.btjd - e['T0']) / e['P']
    sig_phi = np.sqrt((e['sT0'] / e['P']) ** 2 + (ncycle * e['sP'] / e['P']) ** 2)
    g['days_from_centre'] = days_signed
    g['sigma_phase'] = sig_phi
    g['sigma_days'] = sig_phi * e['P']
    g['in_fade_1sigma'] = (np.abs(days_signed) <= (0.025 if key == 'A' else 0.017) * e['P'] + g.sigma_days)
    print('=' * 70)
    print(key, 'visits within 1.5x window + ephemeris sigma:')
    sel = g[(np.abs(days_signed) < (0.04 if key == 'A' else 0.03) * e['P'] + g.sigma_days)]
    sel = sel.assign(date=[t.iso[:10] for t in Time(sel.btjd + 2457000.0, format='jd')])
    print(sel[['band', 'visit', 'btjd', 'date', 'phase', 'days_from_centre', 'sigma_days',
               'mag_wmean', 'err_eff', 'in_narrow']].sort_values(['band', 'phase']).to_string(index=False))
    print('\nin_narrow per band:', g.groupby('band').in_narrow.sum().to_dict())
    print('in_wide per band:', g.groupby('band').in_wide.sum().to_dict())
    print('in_opposite per band:', g.groupby('band').in_opposite.sum().to_dict())
    # single visit list dates
    print('\nall visits per band:')
    gg = g.groupby(['band', 'visit']).agg(btjd=('btjd', 'first'), phase=('phase', 'first'),
                                          mag=('mag_wmean', 'first'), n=('n', 'first'),
                                          table=('tables', 'first')).reset_index()
    gg['date'] = [t.iso[:10] for t in Time(gg.btjd + 2457000.0, format='jd')]
    print(gg.sort_values(['band', 'btjd']).to_string(index=False))
