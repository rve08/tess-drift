import requests, json
ra,dec=287.828128353322,42.4573237596416
url="https://mast.stsci.edu/api/v0/invoke"
def caom(filters, cols="obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,dataproduct_type,t_exptime"):
    req={"service":"Mast.Caom.Filtered","format":"json","params":{"columns":cols,"filters":filters}}
    r=requests.post(url,data={"request":json.dumps(req)},timeout=120); print(r.status_code,len(r.text),r.text[:200]); return r.json()
j=caom([{"paramName":"obs_collection","values":["TESS"]},{"paramName":"target_name","values":["158631654"]}])
print("rows",len(j.get("data",[])))
if j.get("data"): print(j["data"][:2])
req={"service":"Mast.Caom.Cone","format":"json","params":{"ra":ra,"dec":dec,"radius":0.02}}
r=requests.post(url,data={"request":json.dumps(req)},timeout=120); print(r.status_code,len(r.text),r.text[:200]); j2=r.json(); print("cone rows",len(j2.get("data",[])))
for row in j2.get("data",[])[:20]: print(row.get("obs_collection"),row.get("target_name"),row.get("obs_id"),row.get("provenance_name"))
