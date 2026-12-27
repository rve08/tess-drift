import requests, json, time
url="https://mast.stsci.edu/api/v0/invoke"
def caom(tn):
    req={"service":"Mast.Caom.Filtered","format":"json","params":{"columns":"obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime","filters":[{"paramName":"obs_collection","values":["TESS"]},{"paramName":"target_name","values":[tn]}]}}
    r=requests.post(url,data={"request":json.dumps(req)},timeout=60); print("tn",tn,r.status_code,len(r.text),flush=True)
    try: return r.json().get("data",[])
    except Exception as e: print(r.text[:200]); return []
for tn in ["279569718","TIC 279569718","158631654","TIC 158631654","KIC 6936699","6936699"]:
    try:
        d=caom(tn); print("  rows",len(d), sorted(set(x.get("provenance_name") for x in d)))
    except Exception as e: print("  err",e)
