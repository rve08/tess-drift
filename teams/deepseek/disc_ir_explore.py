import glob, os
import pandas as pd, numpy as np

OUT = 'teams/deepseek/cache/disc_ir'
pd.set_option('display.width', 250)
pd.set_option('display.max_columns', 60)

for key, (ra, dec) in {'A': (150.6917, -52.3028), 'B': (9.4907176, 60.3732012)}.items():
    print('====================', key)
    for fn in sorted(glob.glob(f'{OUT}/{key}_*.csv')):
        tab = os.path.basename(fn)[2:-4]
        if tab == 'manifest':
            continue
        d = pd.read_csv(fn)
        if len(d) == 0:
            print(tab, 'empty'); continue
        sep = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
        print('---', tab, 'rows', len(d), 'sep arcsec min/med/max %.2f %.2f %.2f' % (sep.min(), sep.median(), sep.max()))
        print('cols:', list(d.columns))
        cols = [c for c in ['mjd', 'w1mpro', 'w1sigmpro', 'w2mpro', 'w2sigmpro', 'w1snr', 'w2snr',
                            'ph_qual', 'cc_flags', 'w1sat', 'w2sat', 'nb', 'na', 'qual_frame',
                            'qi_fact', 'saa_sep', 'moon_masked', 'sso_flg', 'w1rchi2', 'w2rchi2']
                if c in d.columns]
        print(d[cols].describe(include='all').to_string()[:3000])
        if 'ph_qual' in d.columns:
            print('ph_qual:', d.ph_qual.value_counts().to_dict())
        if 'cc_flags' in d.columns:
            print('cc_flags:', d.cc_flags.value_counts().head(15).to_dict())
        for c in ['nb', 'na', 'moon_masked', 'sso_flg', 'qual_frame']:
            if c in d.columns:
                print(c, d[c].value_counts().head(10).to_dict())
