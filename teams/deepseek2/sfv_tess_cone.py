"""64-ds2-a best-15 follow-up: for the 7 stars whose CAOM target_name query gave 0 rows,
try a small cone search at the star's position (1 request each)."""
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
LOG = OUT / 'sfv_request_log.txt'
T = 'https://mast.stsci.edu/api/v0/invoke'
top = pd.read_csv(OUT / 'sfv_best15.csv')
u = pd.read_csv(OUT / 'unsearched_1554.csv')
zero = [167389970, 377217925, 446519843, 276524768, 253871023, 44048453, 134357753]
for tic in zero:
    dest = OUT / f'sfv_tess_products_{tic}_cone.csv'
    if dest.exists() and dest.stat().st_size > 20:
        print('exists', tic); continue
    row = u[u.tic == tic].iloc[0]
    req = {"service": "Mast.Caom.Cone", "format": "json", "pagesize": 2000,
           "params": {"ra": float(row.ra), "dec": float(row.dec), "radius": 0.01}}
    r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
    with open(LOG, 'a') as h:
        h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} CONE {tic} status {r.status_code} bytes {len(r.content)}\n')
    print(tic, r.status_code, len(r.content), flush=True)
    try:
        d = pd.DataFrame(r.json().get('data', [])) if r.status_code == 200 else pd.DataFrame()
    except Exception:
        d = pd.DataFrame()
    d.to_csv(dest, index=False)
    print('  rows', len(d), ('target_name: ' + str(d.target_name.unique()[:5])) if len(d) else '')
    if len(d):
        print(d.groupby(['target_name','provenance_name','dataproduct_type']).size().head(20).to_string())
    time.sleep(0.5)
