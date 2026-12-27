import requests,json
u='https://mast.stsci.edu/api/v0/invoke'
ra,dec=19.252656,-16.322388
# CAOM filtered by position box and collection
filters=[{'paramName':'obs_collection','values':['TESS']},{'paramName':'dataproduct_type','values':['timeseries']},{'paramName':'s_ra','values':[ra]},{'paramName':'s_dec','values':[dec]}]
# try cone via Mast.Caom.Cone? simpler use query with box not equality
req={"service":"Mast.Caom.Filtered","format":"json","pagesize":200,"params":{"columns":"obs_id,target_name,sequence_number,provenance_name,t_exptime,dataproduct_type,dataURL,s_ra,s_dec","filters":filters}}
r=requests.post(u,data={'request':json.dumps(req)},timeout=60); print(r.status_code,len(r.text),r.text[:1000])
