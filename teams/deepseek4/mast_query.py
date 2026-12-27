import json, pathlib, sys, time
import pandas as pd
import requests

TEAM = pathlib.Path('teams/deepseek4')
URL = 'https://mast.stsci.edu/api/v0/invoke'
tics = [str(x) for x in pd.read_csv(sys.argv[1])['tic'].dropna().astype('int64').unique()]
out = TEAM / (sys.argv[2] if len(sys.argv) > 2 else 'mast_products.json')
print('query', len(tics), 'TICs', flush=True)
req = {
    'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 100000,
    'params': {
        'columns': 'obs_id,target_name,sequence_number,provenance_name,t_exptime,dataURL,t_min,t_max,obs_collection,dataproduct_type,s_ra,s_dec',
        'filters': [
            {'paramName': 'target_name', 'values': tics},
            {'paramName': 'dataproduct_type', 'values': ['timeseries']},
        ],
    },
}
last = None
for k in range(5):
    try:
        t = time.time()
        r = requests.post(URL, data={'request': json.dumps(req)}, timeout=(30, 600))
        print('http', r.status_code, len(r.text), round(time.time() - t, 1), flush=True)
        r.raise_for_status()
        j = r.json()
        if j.get('status') == 'ERROR':
            print('API error', j.get('msg'), flush=True)
            last = j.get('msg')
        else:
            out.write_text(json.dumps(j), encoding='utf-8')
            d = pd.DataFrame(j.get('data', []))
            print('rows', len(d), 'tics', d.target_name.nunique() if len(d) else 0, flush=True)
            if len(d):
                print(d.groupby('provenance_name').size().to_string(), flush=True)
            sys.exit(0)
    except Exception as e:
        last = repr(e)[:300]
        print('retry', k, last, flush=True)
    time.sleep(5 * (k + 1))
print('FAILED', last)
sys.exit(1)
