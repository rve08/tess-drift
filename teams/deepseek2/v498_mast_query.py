import requests,json,pandas as pd
T='https://mast.stsci.edu/api/v0/invoke'
filters=[{"paramName":"target_name","values":["13968858"]},{"paramName":"dataproduct_type","values":["timeseries"]}]
cols='obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL'
req={"service":"Mast.Caom.Filtered","format":"json","pagesize":2000,"params":{"columns":cols,"filters":filters}}
r=requests.post(T,data={"request":json.dumps(req)},timeout=180); print(r.status_code,len(r.text)); d=pd.DataFrame(r.json()['data']); print(len(d)); print(d.groupby(['provenance_name','t_exptime']).size()); print(d[['provenance_name','sequence_number','t_exptime','dataURL']].to_string(max_rows=80))
d.to_csv('teams/deepseek2/cache/v498_mast_products.csv',index=False)
