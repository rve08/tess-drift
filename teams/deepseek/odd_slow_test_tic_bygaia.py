import requests, json, time
URL="https://mast.stsci.edu/api/v0/invoke"
for param in ("GAIA", "gaia_source_id"):
    req={"service":"Mast.Catalogs.Filtered.Tic","format":"json","pagesize":10,
         "params":{"columns":"ID,GAIA,ra,dec,Tmag,dstArcSec,Teff,logg,rad,mass",
                   "filters":[{"paramName":param,"values":[477083425351097216]}]}}
    t0=time.time()
    try:
        r=requests.post(URL,data={"request":json.dumps(req)},timeout=120)
        print(param,r.status_code,round(time.time()-t0,1),r.text[:400])
    except Exception as e: print(param,"FAIL",repr(e)[:200])
# also try multi values
req={"service":"Mast.Catalogs.Filtered.Tic","format":"json","pagesize":100,
     "params":{"columns":"ID,GAIA,ra,dec,Tmag,Teff,logg,rad,mass",
               "filters":[{"paramName":"GAIA","values":[477083425351097216,2839159891612708992,5692880366604487040]}]}}
t0=time.time()
try:
    r=requests.post(URL,data={"request":json.dumps(req)},timeout=120)
    print("multi",r.status_code,round(time.time()-t0,1),r.text[:800])
except Exception as e: print("multi FAIL",repr(e)[:200])
