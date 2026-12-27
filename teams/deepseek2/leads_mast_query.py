import requests,json,pandas as pd
T='https://mast.stsci.edu/api/v0/invoke'
for tic in ['238878215','76748236']:
    filters=[{"paramName":"target_name","values":[tic]},{"paramName":"dataproduct_type","values":["timeseries"]}]
    cols='obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL'
    req={"service":"Mast.Caom.Filtered","format":"json","pagesize":2000,"params":{"columns":cols,"filters":filters}}
    r=requests.post(T,data={"request":json.dumps(req)},timeout=180); print(tic,r.status_code,len(r.text)); d=pd.DataFrame(r.json()['data']); print(len(d)); print(d.groupby(['provenance_name','t_exptime']).size().to_string());
    d.to_csv(f'teams/deepseek2/cache/lead_{tic}_mast_products.csv',index=False)
    print(d[d.provenance_name.isin(['SPOC','TESS-SPOC'])][['provenance_name','sequence_number','t_exptime','dataURL']].sort_values(['provenance_name','sequence_number']).to_string(max_rows=80))
