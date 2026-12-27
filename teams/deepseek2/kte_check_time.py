"""Cross-check QLP 30-min times against SPOC/TESS-SPOC on the same sector."""
import glob, os, re, sys
import numpy as np
import pandas as pd
import requests
from astropy.io import fits

OUT = 'teams/deepseek2/cache/kill_the_eight/checktime'
os.makedirs(OUT, exist_ok=True)
d = pd.read_csv('teams/deepseek2/cache/kill_the_eight/tess_207496306_products.csv', dtype={'target_name': str})
rows = d[(d.sequence_number == 19) & (d.provenance_name.isin(['SPOC', 'TESS-SPOC']))]
print(rows[['provenance_name', 't_exptime', 'dataURL']].to_string(index=False))

for _, r in rows.iterrows():
    url = str(r.dataURL)
    if not (url.endswith('_lc.fits') or url.endswith('_tp')):
        continue
    # build the real file uri for TESS-SPOC tp rows
    uri = url
    if uri.endswith('_tp'):
        uri = uri[:-3] + '_lc.fits'
    fn = uri.split('/')[-1]
    dest = os.path.join(OUT, fn)
    if not os.path.exists(dest) or os.path.getsize(dest) < 20000:
        u = 'https://mast.stsci.edu/api/v0.1/Download/file?uri=' + requests.utils.quote(uri, safe='')
        rr = requests.get(u, timeout=180)
        print('dl', r.provenance_name, r.t_exptime, rr.status_code, len(rr.content), fn[:60])
        if rr.status_code == 200 and len(rr.content) > 20000:
            open(dest, 'wb').write(rr.content)
    if os.path.exists(dest):
        h = fits.open(dest); dd = h[1].data
        print('  cols', dd.columns.names)
        print('  t', dd['TIME'][:2], dd['TIME'][-2:])
        h.close()
