import time,requests,json,pandas as pd
from astroquery.mast import Catalogs
c=Catalogs.query_criteria(catalog='TIC',ID='93373156'); r=c.to_pandas().iloc[0]; print({k:r[k] for k in ['ID','ra','dec','Tmag','GAIA','TWOMASS','Vmag','d','Teff','rad','mass'] if k in r})
req={'service':'Mast.Caom.Filtered','format':'json','pagesize':2000,'params':{'columns':'obs_id,target_name,sequence_number,provenance_name,t_exptime,dataURL','filters':[{'paramName':'target_name','values':['93373156']},{'paramName':'dataproduct_type','values':['timeseries']}]}}
rr=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=120); d=pd.DataFrame(rr.json()['data']); print('products',len(d)); print(d.groupby(['provenance_name','t_exptime']).size().to_string()); print(d[d.provenance_name.isin(['SPOC','TESS-SPOC','QLP'])][['provenance_name','sequence_number','t_exptime']].sort_values(['provenance_name','sequence_number']).to_string(max_rows=100)); d.to_csv('teams/deepseek2/cache/kill933_products.csv',index=False)
# Gaia neighbours via TAP around coords
ra,dec=float(r.ra),float(r.dec)
from astropy.coordinates import SkyCoord
cc=Catalogs.query_region(SkyCoord(ra,dec,unit='deg'),radius=0.01,catalog='TIC'); print('TIC neighbours',cc.to_pandas()[['ID','GAIA','ra','dec','Tmag','d','contratio']].to_string())
