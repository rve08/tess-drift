import os, warnings
warnings.filterwarnings('ignore')
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.vizier import Vizier
import pandas as pd

OUT = 'cache/disc_spectra/survey'
os.makedirs(OUT, exist_ok=True)
Vizier.ROW_LIMIT = 10000
v = Vizier(columns=['*'], vizier_server='vizier.cfa.harvard.edu')

targets = {'A': SkyCoord(150.6916509141691, -52.30277619958889, unit='deg'),
           'B': SkyCoord(9.490717619498879, 60.373201233679865, unit='deg')}

# Catalog column inspection and queries
for cat in ['II/341/vphasp', 'II/386/vphasplus32', 'II/321/iphas2']:
    for name, c in targets.items():
        try:
            r = v.query_region(c, radius=15*u.arcsec, catalog=cat)
        except Exception as e:
            print('ERR', cat, name, repr(e)[:200]); continue
        print('===', cat, name, 'tables', len(r))
        for t in r:
            print('cols:', list(t.colnames))
            print('meta:', t.meta.get('name'), t.meta.get('description'))
            print('n', len(t))
            if len(t):
                df = t.to_pandas()
                sep = c.separation(SkyCoord(df['RAJ2000'].values, df['DEJ2000'].values, unit='deg'))
                df['sep_arcsec'] = sep.arcsec
                df = df.sort_values('sep_arcsec')
                p = os.path.join(OUT, '%s_%s.csv' % (name, cat.replace('/', '_')))
                df.to_csv(p, index=False)
                print(df.head(5).to_string(max_colwidth=30)[:2500])
