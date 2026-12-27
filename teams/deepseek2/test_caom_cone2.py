import requests,json,pandas as pd
u='https://mast.stsci.edu/api/v0/invoke'
req={"service":"Mast.Caom.Cone","format":"json","pagesize":2000,"params":{"ra":19.252656,"dec":-16.322388,"radius":0.02}}
r=requests.post(u,data={'request':json.dumps(req)},timeout=120); j=r.json(); d=pd.DataFrame(j['data']); print(d.columns.tolist()); print(d.groupby(['obs_collection','dataproduct_type']).size()); print(d[d.dataproduct_type=='timeseries'][['target_name','provenance_name','sequence_number','t_exptime','dataURL']].to_string(max_rows=20))
