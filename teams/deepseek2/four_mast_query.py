import requests,json,pandas as pd
T='https://mast.stsci.edu/api/v0/invoke'
for tic in ['470026602','306768262','11479549','195335089']:
    filters=[{"paramName":"target_name","values":[tic]},{"paramName":"dataproduct_type","values":["timeseries"]}]
    cols='obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL'
    req={"service":"Mast.Caom.Filtered","format":"json","pagesize":2000,"params":{"columns":cols,"filters":filters}}
    r=requests.post(T,data={"request":json.dumps(req)},timeout=180); d=pd.DataFrame(r.json()['data']) if r.status_code==200 else pd.DataFrame()
    print('\n===',tic,'status',r.status_code,'rows',len(d))
    if len(d):
      print(d.groupby(['provenance_name','t_exptime']).size().to_string())
      print(d[d.provenance_name.isin(['SPOC','TESS-SPOC','QLP'])][['provenance_name','sequence_number','t_exptime','dataURL']].sort_values(['provenance_name','sequence_number']).to_string(max_rows=200))
    d.to_csv(f'teams/deepseek2/cache/four_{tic}_mast_products.csv',index=False)
