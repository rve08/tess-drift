import requests,json,time,pandas as pd,numpy as np
u='https://mast.stsci.edu/api/v0/invoke'
g=pd.read_csv('teams/deepseek2/tip_ranked.csv')
for k in [0,1,2]:
 r=g.iloc[k]; t0=time.time(); req={"service":"Mast.Caom.Cone","format":"json","pagesize":500,"params":{"ra":float(r.ra),"dec":float(r.dec),"radius":0.01}}; rr=requests.post(u,data={'request':json.dumps(req)},timeout=60); print(k,'time',round(time.time()-t0,1),'status',rr.status_code,'len',len(rr.text)); j=rr.json(); d=pd.DataFrame(j['data']); 
 if len(d):
  d=d[d.obs_collection=='TESS']; print('TESS rows',len(d));
  ts=d[d.dataproduct_type=='timeseries']; print(ts.groupby('target_name').agg(n=('sequence_number','nunique'),sra=('s_ra','mean'),sdec=('s_dec','mean'),provs=('provenance_name',lambda x:','.join(sorted(set(x))))).to_string());
  print(ts[['target_name','sequence_number','provenance_name','t_exptime']].drop_duplicates().head(20).to_string(index=False))
