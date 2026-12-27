"""Download DASCH DR7 APASS light curves (and nearby APASS candidates) via the
public Starglass API.  Rule: teams/deepseek/rule_old_plates.md, sha256 4379be9e...
"""
import json
import os
import time

import requests

OUT = 'teams/deepseek/cache/old_plates'
os.makedirs(OUT, exist_ok=True)
BASE = 'https://api.starglass.cfa.harvard.edu/public/dasch/dr7'
H = {'accept': 'application/json'}

T = {'A': (150.6917, -52.3028), 'B': (9.4907176, 60.3732012)}


def post(fname, endpoint, body, tries=5):
    fn = os.path.join(OUT, fname + '.json')
    for k in range(tries):
        try:
            r = requests.post(f'{BASE}/{endpoint}', json=body, headers=H, timeout=300)
            print(endpoint, r.status_code, len(r.content), r.text[:120].replace('\n', ' '))
            if r.status_code == 200:
                try:
                    j = r.json()
                except Exception:
                    j = r.text
                with open(fn, 'w', encoding='utf-8') as f:
                    json.dump(j, f)
                return j
            if r.status_code == 429:
                time.sleep(10 * (k + 1))
            else:
                time.sleep(3)
        except Exception as e:
            print(endpoint, 'ERR', repr(e)[:200])
            time.sleep(3)
    return None


def parse_table(j):
    """The API returns a JSON list of CSV-record strings (first = header)."""
    import csv, io
    if isinstance(j, str):
        try:
            j = json.loads(j)
        except Exception:
            return None
    if isinstance(j, dict):
        # maybe wrapped
        for k in ['rows', 'data', 'results', 'table', 'lightcurve']:
            if k in j:
                j = j[k]
                break
    if not isinstance(j, list) or len(j) == 0:
        print('unexpected response type', type(j), str(j)[:300])
        return None
    txt = '\n'.join(x if isinstance(x, str) else str(x) for x in j)
    return list(csv.DictReader(io.StringIO(txt)))


if __name__ == '__main__':
    for key, (ra, dec) in T.items():
        j = post(f'{key}_querycat', 'querycat', dict(refcat='apass', ra_deg=ra, dec_deg=dec, radius_arcsec=30))
        rows = parse_table(j)
        print('===', key, 'querycat rows', None if rows is None else len(rows))
        if rows:
            print('columns:', list(rows[0].keys()))
            print('all candidates:')
            print(json.dumps(rows, indent=0)[:5000])
        # we need to see the catalog columns to identify ref_number, gsc_bin_index etc.
        print(json.dumps(j)[:1200] if isinstance(j, (list, dict)) else str(j)[:1200])
