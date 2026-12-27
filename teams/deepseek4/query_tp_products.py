import json, pandas as pd, requests
j = json.load(open('teams/deepseek4/mast_products_pixels.json'))
d = pd.DataFrame(j['data'])
for tic, sec in [('387107961', 104), ('441738417', 54), ('441738417', 86), ('170185718', 81)]:
    rows = d[(d.target_name.astype(str) == tic) & (pd.to_numeric(d.sequence_number) == sec)]
    print('\n', tic, sec)
    print(rows[['obsid','provenance_name','t_exptime','dataproduct_type','dataURL']].to_string(index=False))
    obs = ','.join(str(int(x)) for x in rows.obsid.dropna().unique())
    if not obs: continue
    req = {'service': 'Mast.Caom.Products', 'format': 'json', 'pagesize': 2000, 'params': {'obsid': obs}}
    r = requests.post('https://mast.stsci.edu/api/v0/invoke', data={'request': json.dumps(req)}, timeout=180)
    print('prod http', r.status_code, len(r.text))
    jj = r.json()
    if jj.get('data'):
        p = pd.DataFrame(jj['data'])
        print(p[['productFilename','productSubGroupDescription','size','dataURI']].to_string(index=False)[:3000])
    else:
        print(str(jj)[:300])
