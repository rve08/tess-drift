"""ZTF light curve of the Cassiopeia star B from the IRSA ZTF light-curve service."""
import io
import os

import pandas as pd
import requests

OUT = 'teams/deepseek/cache/disc_ir'
RA, DEC = 9.4907176, 60.3732012
url = 'https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves'
params = dict(POS=f'CIRCLE {RA} {DEC} {2.0/3600:.8f}', FORMAT='CSV', BAD_CATFLAGS_MASK=32768)
r = requests.get(url, params=params, timeout=300)
print(r.status_code, len(r.text), r.text[:200].replace('\n', ' | '))
fn = os.path.join(OUT, 'B_ztf_lightcurve.csv')
open(fn, 'w', encoding='utf-8', newline='').write(r.text)
if r.ok and r.text.startswith('oid'):
    d = pd.read_csv(io.StringIO(r.text))
    print(d.columns.tolist())
    print('rows', len(d), 'oids', d.oid.nunique(), 'filters', d.filtercode.value_counts().to_dict())
    print(d.head().to_string())
    print('mjd range', d.mjd.min(), d.mjd.max())
    print('per oid/filter:')
    print(d.groupby(['oid', 'filtercode']).agg(n=('mag', 'size'), ra=('ra', 'first'), dec=('dec', 'first'),
                                               mjd0=('mjd', 'min'), mjd1=('mjd', 'max')).to_string())
    print('catflags:', d.catflags.value_counts().head(10).to_dict())
