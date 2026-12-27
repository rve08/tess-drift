import requests,json,time,pathlib,pandas as pd
URL="https://mast.stsci.edu/api/v0/invoke"
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
OUT=pathlib.Path("cache/odd_eclipses/scanangle"); OUT.mkdir(exist_ok=True)
rows=[]
for tic in u.tic.dropna().unique():
    req={"service":"Mast.Caom.Filtered","format":"json","pagesize":5000,
         "params":{"columns":"provenance_name,sequence_number,t_exptime,t_min,t_max,dataURL,obs_id,target_name",
                   "filters":[{"paramName":"target_name","values":[str(tic)]},
                              {"paramName":"dataproduct_type","values":["timeseries"]}]}}
    j=None
    for k in range(4):
        try:
            r=requests.post(URL,data={"request":json.dumps(req)},timeout=180)
            if r.status_code==200: j=r.json(); break
        except Exception as e: print("err",repr(e)[:80])
        time.sleep(3)
    if j is None: print("FAIL",tic); continue
    n=0
    for x in j.get("data",[]):
        prov=str(x.get("provenance_name")); url=str(x.get("dataURL",""))
        if prov in ("SPOC","TESS-SPOC","QLP") and url.endswith(".fits") and "dvt" not in url and "fast" not in url:
            rows.append(dict(tic=str(tic),provenance=prov,sector=int(x["sequence_number"]),exptime=float(x.get("t_exptime") or 0),
                             tmin=x.get("t_min"),tmax=x.get("t_max"),dataURL=url,target=x.get("target_name"))); n+=1
    print(tic,"products",n,"provenances",pd.DataFrame(rows).tail(n).provenance.value_counts().to_dict() if n else {},flush=True)
d=pd.DataFrame(rows); d.to_csv(OUT/"tess_products.csv",index=False)
print(d.groupby(["tic","provenance"]).size().to_string())
