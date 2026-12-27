import requests,json
u='https://mast.stsci.edu/api/v0/invoke'
req={"service":"Mast.Caom.Cone","format":"json","pagesize":50,"params":{"ra":19.252656,"dec":-16.322388,"radius":0.02}}
r=requests.post(u,data={'request':json.dumps(req)},timeout=120); print(r.status_code,len(r.text),r.text[:1000]); print(r.text[:200])
if r.status_code==200:
 j=r.json(); print(j.keys()); print(j['data'][:2])
