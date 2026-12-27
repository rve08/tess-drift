import time,requests,json,pandas as pd
from astroquery.mast import Catalogs
t=time.time(); c=Catalogs.query_criteria(catalog='TIC',ID='219469945'); print('TIC time',time.time()-t,len(c)); r=c.to_pandas().iloc[0]; print({k:r[k] for k in ['ID','ra','dec','Tmag','GAIA','TWOMASS','TYC','Vmag','d','Teff','rad','mass'] if k in r})
p='/teams/x'
u='https://mast.stsci.edu/api/v0/invoke'; filters=[{'paramName':'target_name','values':['219469945']},{'paramName':'dataproduct_type','values':['timeseries']}]; cols='obs_id,target_name,sequence_number,provenance_name,t_exptime,dataURL'; req={'service':'Mast.Caom.Filtered','format':'json','pagesize':2000,'params':{'columns':cols,'filters':filters}}; rr=requests.post(u,data={'request':json.dumps(req)},timeout=120); d=pd.DataFrame(rr.json()['data']); print('products',len(d)); print(d.groupby(['provenance_name','t_exptime']).size().to_string()); print(d[d.provenance_name.isin(['SPOC','TESS-SPOC','QLP'])][['provenance_name','sequence_number','t_exptime','dataURL']].sort_values(['provenance_name','sequence_number']).to_string(max_rows=100)); d.to_csv('teams/deepseek2/cache/kill219_products.csv',index=False)
r2=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/resolve',params={'q':'TIC 219469945'},timeout=60); print('ASASN',r2.status_code,r2.text[:300]);
try:
 j=r2.json(); cs=j.get('candidates',[]); 
 if cs:
  sid=cs[0]['star_id']; r3=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc',params={'format':'csv','cols':'full'},timeout=120); print('lc',len(r3.text)); open('teams/deepseek2/cache/leads/asassn_219469945.csv','w',encoding='utf-8').write(r3.text)
except Exception as e: print('asassn err',e)
