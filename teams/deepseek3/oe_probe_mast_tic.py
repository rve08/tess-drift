import requests,json,pandas as pd
URL="https://mast.stsci.edu/api/v0/invoke"
def post(req,tries=3):
    for k in range(tries):
        try:
            r=requests.post(URL,data={"request":json.dumps(req)},timeout=180); 
            if r.status_code==200: return r.json()
            print("http",r.status_code)
        except Exception as e: print("err",repr(e)[:100])
    return {}
ids=[3042596102832555648,3140902711618559872,405633685146760320]
req={"service":"Mast.Catalogs.Filtered.Tic","format":"json","pagesize":100,"params":{"columns":"ID,GAIA,ra,dec,Tmag","filters":[{"paramName":"GAIA","values":[str(i) for i in ids]}]}}
j=post(req); print("result",len(j.get("data",[]))); print(j.get("data",[])[:5]); print(str(j)[:300])
