"""Download WISE / NEOWISE single exposures inside 3 arcsec for both targets.

Rule: teams/deepseek/rule_discs_infrared.md (sha256 1577d2e9...).
Raw CSVs are kept in teams/deepseek/cache/disc_ir/.
"""
import json
import os
import time

import requests

OUT = 'teams/deepseek/cache/disc_ir'
os.makedirs(OUT, exist_ok=True)

TARGETS = {
    'A': dict(tic='135917659', ra=150.6917, dec=-52.3028),
    'B': dict(tic='GaiaDR4_427087807010098048', ra=9.4907176, dec=60.3732012),
}
TABLES = ['neowiser_p1bs_psd', 'allsky_4band_p1bs_psd', 'allsky_3band_p1bs_psd',
          'allsky_2band_p1bs_psd', 'allwise_p3as_mep']

URL = 'https://irsa.ipac.caltech.edu/TAP/sync'
manifest = []
for key, t in TARGETS.items():
    for tab in TABLES:
        q = (f"SELECT * FROM {tab} WHERE CONTAINS(POINT('ICRS',ra,dec),"
             f"CIRCLE('ICRS',{t['ra']},{t['dec']},{3.0/3600.0}))=1")
        fn = os.path.join(OUT, f"{key}_{tab}.csv")
        status = None
        for attempt in range(4):
            try:
                r = requests.get(URL, params=dict(QUERY=q, FORMAT='CSV'),
                                 timeout=300)
                status = r.status_code
                if r.status_code == 200:
                    with open(fn, 'w', encoding='utf-8', newline='') as f:
                        f.write(r.text)
                    break
                print(key, tab, 'HTTP', r.status_code, r.text[:200].replace('\n', ' '))
            except Exception as e:  # network hiccup
                print(key, tab, 'attempt', attempt, repr(e)[:200])
            time.sleep(5)
        n = None
        if status == 200 and os.path.exists(fn):
            n = sum(1 for _ in open(fn, encoding='utf-8')) - 1
        manifest.append(dict(target=key, table=tab, status=status, rows=n, file=fn))
        print(key, tab, status, n, flush=True)

with open(os.path.join(OUT, 'manifest.json'), 'w') as f:
    json.dump(manifest, f, indent=1)
print('done')
