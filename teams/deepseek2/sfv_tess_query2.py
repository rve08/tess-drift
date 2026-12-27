"""64-ds2-a best-15 follow-up: individual MAST CAOM queries (1 POST per star) for the 11
stars without a shared TESS light curve.  Request accounting: sfv_request_log.txt."""
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
LOG = OUT / 'sfv_request_log.txt'
T = 'https://mast.stsci.edu/api/v0/invoke'
top = pd.read_csv(OUT / 'sfv_best15.csv')
tics = [str(int(x)) for x in top.tic]
CACHED = ['210325050', '289335451', '184312567', '301014606']
need = [t for t in tics if t not in CACHED]
for tic in need:
    dest = OUT / f'sfv_tess_products_{tic}.csv'
    if dest.exists() and dest.stat().st_size > 30:
        print('exists', tic, sum(1 for _ in open(dest)) - 1); continue
    req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 2000,
           "params": {"columns": "obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL",
                      "filters": [{"paramName": "target_name", "values": [tic]},
                                  {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
    r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
    with open(LOG, 'a') as h:
        h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} CAOM {tic} status {r.status_code} bytes {len(r.content)}\n')
    print(tic, r.status_code, len(r.content), flush=True)
    try:
        d = pd.DataFrame(r.json().get('data', [])) if r.status_code == 200 else pd.DataFrame()
    except Exception:
        d = pd.DataFrame()
    d.to_csv(dest, index=False)
    print('  rows', len(d), d.provenance_name.value_counts().to_dict() if len(d) else {})
    time.sleep(0.5)
