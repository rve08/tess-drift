import os, json, struct, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np

OUT = 'teams/gemini/cache/hidden'
os.makedirs(OUT + '/tess', exist_ok=True)

# Also check if any 2-min SPOC observations exist via Mast.Caom.Filtered + Products
req_spoc = {
    'service': 'Mast.Caom.Filtered',
    'format': 'json',
    'params': {
        'columns': 'obsid,obs_id,target_name,provenance_name,sequence_number',
        'filters': [
            {'paramName': 'obs_collection', 'values': ['TESS']},
            {'paramName': 'dataproduct_type', 'values': ['timeseries']},
            {'paramName': 'target_name', 'values': ['155168028', '30745962']},
            {'paramName': 'provenance_name', 'values': ['SPOC']},
        ]
    }
}
try:
    d_sp = json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',
        data=urllib.parse.urlencode({'request': json.dumps(req_spoc)}).encode()), timeout=45).read().decode()).get('data', [])
    print('2-min SPOC obs count:', len(d_sp))
    if d_sp:
        obsids = [str(x['obsid']) for x in d_sp]
        req_pr = {'service': 'Mast.Caom.Products', 'format': 'json', 'params': {'obsid': ','.join(obsids)}}
        prods = json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',
            data=urllib.parse.urlencode({'request': json.dumps(req_pr)}).encode()), timeout=60).read().decode()).get('data', [])
        spoc_uris = [(str(int(p.get('obs_id','0').split('-')[2])), 'SPOC', p['dataURI']) for p in prods if str(p.get('dataURI','')).endswith('_lc.fits')]
        print('Found 2-min SPOC _lc.fits:', len(spoc_uris))
    else:
        spoc_uris = []
except Exception as e:
    print('SPOC query err:', e); spoc_uris = []

obs_list = json.load(open(f'{OUT}/mast_obs.json'))
tasks = []
for o in obs_list:
    u = o.get('dataURL')
    if u and u.endswith('.fits'):
        tic = str(int(o['target_name']))
        prov = o['provenance_name']
        sec = int(o['sequence_number'])
        fn = f"{OUT}/tess/{tic}_s{sec:04d}_{prov}.fits"
        tasks.append((fn, u))
for tic, prov, u in spoc_uris:
    import re
    m = re.search(r'-s(\d{4})-', u)
    sec = int(m[1]) if m else 0
    fn = f"{OUT}/tess/{tic}_s{sec:04d}_{prov}.fits"
    tasks.append((fn, u))

def dl_one(item):
    fn, uri = item
    if os.path.exists(fn) and os.path.getsize(fn) > 5000:
        return fn, os.path.getsize(fn)
    url = 'https://mast.stsci.edu/api/v0.1/Download/file?' + urllib.parse.urlencode({'uri': uri})
    for _ in range(3):
        try:
            raw = urllib.request.urlopen(url, timeout=90).read()
            if raw[:6] == b'SIMPLE':
                open(fn, 'wb').write(raw)
                return fn, len(raw)
        except Exception as e:
            err = e
    return fn, -1

with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(dl_one, tasks))
for fn, sz in res:
    print(f"  {os.path.basename(fn)}: {sz} bytes")
