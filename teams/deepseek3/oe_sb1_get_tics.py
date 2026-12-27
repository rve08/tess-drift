import requests,json,pandas as pd,time
URL="https://mast.stsci.edu/api/v0/invoke"
s=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})
ids=s.source_id.tolist()
out=[]
for k in range(0,len(ids),1200):
    chunk=ids[k:k+1200]
    req={"service":"Mast.Catalogs.Filtered.Tic","format":"json","pagesize":3000,"params":{"columns":"ID,GAIA,ra,dec,Tmag,e_Tmag,Vmag,Teff,logg,rad,mass,contratio","filters":[{"paramName":"GAIA","values":chunk}]}}
    got=None
    for tr in range(4):
        try:
            r=requests.post(URL,data={"request":json.dumps(req)},timeout=300)
            if r.status_code==200:
                j=r.json(); got=j; break
        except Exception as e: print("err",repr(e)[:100])
        time.sleep(5)
    if got is None: print("chunk fail",k); continue
    data=got.get("data",[])
    print("chunk",k,len(chunk),"->",len(data),got.get("status"))
    out+=data
print("total TIC rows",len(out))
t=pd.DataFrame(out); t.to_csv("cache/odd_eclipses/scanangle_tics.csv",index=False)
print(t.shape, list(t.columns)); print(t.head().to_string())
print("unique GAIA matched",t.GAIA.nunique() if len(t) else 0)
