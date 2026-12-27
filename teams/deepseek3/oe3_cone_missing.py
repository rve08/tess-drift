import requests,json,pandas as pd,time,pathlib
OUT=pathlib.Path("cache/odd_eclipses/seven_dips"); URL="https://mast.stsci.edu/api/v0/invoke"
coords={"176615103":(87.54028,-0.61168,[1475.43]),"187261476":(72.66405,40.85792,[2917.72])}
def post(req):
 for k in range(4):
  try:
   r=requests.post(URL,data={"request":json.dumps(req)},timeout=180)
   if r.status_code==200: return r.json()
  except Exception as e: print("err",repr(e)[:100])
  time.sleep(4)
 return {}
for tic,(ra,dec,dips) in coords.items():
    req={"service":"Mast.Caom.Cone","format":"json","pagesize":2000,"params":{"ra":ra,"dec":dec,"radius":0.02}}
    j=post(req); d=pd.DataFrame(j.get("data",[]))
    print("cone",tic,len(d))
    if len(d):
        d["tmin_btjd"]=pd.to_numeric(d.get("t_min"),errors="coerce")-57000.0 if "t_min" in d else float("nan")
        d["tmax_btjd"]=pd.to_numeric(d.get("t_max"),errors="coerce")-57000.0 if "t_max" in d else float("nan")
        if "dataproduct_type" in d: d=d[d.dataproduct_type=="timeseries"]
        print(d[["target_name","provenance_name","sequence_number","t_exptime","tmin_btjd","tmax_btjd","dataURL"]].head(30).to_string())
        rows=[]
        for x in d.to_dict("records"):
            u=str(x.get("dataURL",""))
            if x.get("provenance_name") in ("SPOC","TESS-SPOC","QLP") and u.endswith(".fits"):
                rows.append(dict(tic=tic,provenance=x.get("provenance_name"),sector=int(x["sequence_number"]),exptime=float(x.get("t_exptime") or 0),tmin=float(x.get("t_min") or 0),tmax=float(x.get("t_max") or 0),dataURL=u,filename=u.split("/")[-1]))
        dd=pd.DataFrame(rows); dd.to_csv(OUT/f"products_{tic}.csv",index=False)
        print("saved",tic,len(dd),"sectors",sorted(dd.sector.unique().tolist()) if len(dd) else [])
        for tt in dips:
            mm=dd[(dd.tmin-57000-0.15<=tt)&(dd.tmax-57000+0.15>=tt)] if len(dd) else dd
            print(" dip",tt,"sectors",sorted(mm.sector.unique().tolist()) if len(dd) else [])
