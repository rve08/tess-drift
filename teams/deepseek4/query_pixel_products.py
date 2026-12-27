import json, time, requests
ids = ['441738417', '170185718', '387107961', '384031569']
req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 50000,
       'params': {'columns': 'obsid,target_name,sequence_number,provenance_name,t_exptime,dataURL,obs_collection,dataproduct_type,s_ra,s_dec,t_min,t_max',
                  'filters': [{'paramName': 'target_name', 'values': ids}]}}
for k in range(5):
    try:
        r = requests.post('https://mast.stsci.edu/api/v0/invoke', data={'request': json.dumps(req)}, timeout=(30, 400))
        print(r.status_code, len(r.text), flush=True)
        j = r.json()
        if j.get('status') == 'ERROR':
            print(j.get('msg')); time.sleep(10); continue
        open('teams/deepseek4/mast_products_pixels.json', 'w').write(json.dumps(j))
        import pandas as pd
        d = pd.DataFrame(j['data'])
        d['fn'] = d.dataURL.fillna('').str.split('/').str[-1]
        print('rows', len(d))
        print(d.groupby(['provenance_name', 'dataproduct_type']).size().to_string())
        print(d[d.fn.str.contains('_tp|_lc|_llc', regex=True)][['target_name','sequence_number','provenance_name','t_exptime','dataproduct_type','dataURL']].head(20).to_string(index=False))
        break
    except Exception as e:
        print('ERR', repr(e)[:300], flush=True); time.sleep(10)
