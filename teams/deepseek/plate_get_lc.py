"""Fetch the DASCH DR7 APASS lightcurves selected by rule_old_plates.md."""
import csv
import io
import json
import os
import time

import requests

OUT = 'teams/deepseek/cache/old_plates'
os.makedirs(OUT, exist_ok=True)
BASE = 'https://api.starglass.cfa.harvard.edu/public/dasch/dr7'
H = {'accept': 'application/json'}

# chosen APASS sources: closest to target; plus B's 14.99-arcsec neighbour (source-splitting check)
SOURCES = {
    'A_primary': dict(refcat='apass', ref_number=410024602521810, gsc_bin_index=17632139,
                      note='APASS_J100246.0-521810 0.06 arcsec from A, stdmag 14.37'),
    'B_primary': dict(refcat='apass', ref_number=400375781602224, gsc_bin_index=157912160,
                      note='APASS_J003757.8+602224 0.01 arcsec from B, stdmag 14.50'),
    'B_neighbour15': dict(refcat='apass', ref_number=11311211039654, gsc_bin_index=157912160,
                          note='N311211039654 14.99 arcsec from B, stdmag 16.83'),
}


def post(fname, endpoint, body, tries=5):
    fn = os.path.join(OUT, fname + '.json')
    for k in range(tries):
        try:
            r = requests.post(f'{BASE}/{endpoint}', json=body, headers=H, timeout=300)
            print(endpoint, body.get('ref_number'), r.status_code, len(r.content),
                  r.text[:100].replace('\n', ' '), flush=True)
            if r.status_code == 200:
                j = r.json()
                with open(fn, 'w', encoding='utf-8') as f:
                    json.dump(j, f)
                return j
            if r.status_code == 429:
                time.sleep(15 * (k + 1))
            else:
                time.sleep(5)
        except Exception as e:
            print(endpoint, 'ERR', repr(e)[:200], flush=True)
            time.sleep(5)
    return None


for name, s in SOURCES.items():
    body = dict(refcat=s['refcat'], ref_number=s['ref_number'], gsc_bin_index=s['gsc_bin_index'])
    j = post(name + '_lightcurve', 'lightcurve', body)
    if j is None:
        print('FAILED', name)
        continue
    rows = list(csv.DictReader(io.StringIO('\n'.join(j))))
    print('===', name, 'rows', len(rows), 'cols', len(rows[0]) if rows else 0)
    print(list(rows[0].keys()) if rows else '')
    print(json.dumps(rows[0])[:1000] if rows else '')
