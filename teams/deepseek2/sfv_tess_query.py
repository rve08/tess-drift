"""64-ds2-a best-15 follow-up: one MAST CAOM query for the TESS timeseries products."""
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
T = 'https://mast.stsci.edu/api/v0/invoke'
top = pd.read_csv(OUT / 'sfv_best15.csv')
tics = [str(int(x)) for x in top.tic]
# exclude stars with a usable shared light curve (deepseek/deepseek4 caches found on disk)
CACHED = ['210325050', '289335451', '184312567', '301014606']
need = [t for t in tics if t not in CACHED]
print('need TESS for', len(need), need)
req = {"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 2000,
       "params": {"columns": "obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL",
                  "filters": [{"paramName": "target_name", "values": need},
                              {"paramName": "dataproduct_type", "values": ["timeseries"]}]}}
t0 = time.time()
r = requests.post(T, data={"request": json.dumps(req)}, timeout=180)
print('status', r.status_code, len(r.content), round(time.time() - t0, 1), flush=True)
if r.status_code == 200:
    try:
        d = pd.DataFrame(r.json().get('data', []))
    except Exception as exc:  # noqa: BLE001
        print('json error', exc, r.text[:300]); d = pd.DataFrame()
else:
    print(r.text[:500]); d = pd.DataFrame()
d.to_csv(OUT / 'sfv_tess_products.csv', index=False)
print('rows', len(d))
if len(d):
    print(d.groupby(['target_name', 'provenance_name', 't_exptime']).size().to_string())
    print(d.head(20).to_string())
