import requests

BASE = 'https://api.starglass.cfa.harvard.edu/public/dasch/dr7'
body = dict(refcat='apass', ra_deg=150.6917, dec_deg=-52.3028, radius_arcsec=30)
for i in range(3):
    r = requests.post(f'{BASE}/querycat', json=body, headers={'accept': 'application/json'}, timeout=300)
    print(i, r.status_code, len(r.text), r.text[:200].replace('\n', ' '))
    r = requests.post('https://api.starglass.cfa.harvard.edu/public/dasch/dr7/querycat', json=body, timeout=300)
    print(i, 'literal', r.status_code, len(r.text), r.text[:100].replace('\n', ' '))
    r = requests.post('https://api.starglass.cfa.harvard.edu/public/dasch/dr7/querycat', json=body,
                      headers={'accept': 'application/json'}, timeout=60)
    print(i, 'literal2', r.status_code, len(r.text), r.text[:100].replace('\n', ' '))
