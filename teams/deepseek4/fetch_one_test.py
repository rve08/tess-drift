import os, io, sys, time, json
import pandas as pd, requests
import numpy as np
sys.path.insert(0, os.path.abspath('teams/deepseek4/pylibs'))
from astropy.io import fits

plan = pd.read_csv('teams/deepseek4/plan_top50.csv', dtype={'tic': str})
row = plan.iloc[0]
uri = row['dataURL']
url = 'https://mast.stsci.edu/api/v0.1/Download/file'
t = time.time()
r = requests.get(url, params={'uri': uri}, timeout=(30, 300), stream=True)
print(r.status_code, r.headers.get('content-length'), round(time.time() - t, 1))
r.raise_for_status()
content = r.content
print('bytes', len(content), 'starts', content[:20])
h = fits.open(io.BytesIO(content))
print('HDUs', [x.name for x in h])
for hdu in h[1:]:
    d = hdu.data
    print(hdu.name, d.names if hasattr(d, 'names') else None, len(d) if d is not None else None)
    print(hdu.header.get('TELAPSE'), hdu.header.get('EXPOSURE'), hdu.header.get('CROWDSAP'), hdu.header.get('MISSION'))
h.close()
os.makedirs('teams/deepseek4/cache', exist_ok=True)
open('teams/deepseek4/cache/test_one.fits', 'wb').write(content)
