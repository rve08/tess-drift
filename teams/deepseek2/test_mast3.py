import requests, json
url="https://mast.stsci.edu/api/v0/invoke"
def caom(tn, extra=None):
    filters=[{"paramName":"target_name","values":[tn]}]
    if extra: filters+=extra
    req={"service":"Mast.Caom.Filtered","format":"json","pagesize":2000,"params":{"columns":"obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime,dataURL","filters":filters}}
    r=requests.post(url,data={"request":json.dumps(req)},timeout=120); print("tn",tn,r.status_code,len(r.text),flush=True)
    try: return r.json().get("data",[])
    except Exception: print(r.text[:200]); return []
d=caom("158631654"); print("all rows",len(d)); 
from collections import Counter
print(Counter((x.get("obs_collection"),x.get("provenance_name"),x.get("dataproduct_type"),round(float(x.get("t_exptime") or 0))) for x in d))
for x in d[:30]: print(x.get("obs_id"),x.get("provenance_name"),x.get("sequence_number"),x.get("t_exptime"),x.get("dataURL"))
