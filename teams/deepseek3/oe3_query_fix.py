import requests,json,time,pandas as pd,pathlib
OUT=pathlib.Path("cache/odd_eclipses/seven_dips")
URL="https://mast.stsci.edu/api/v0/invoke"
T=[("441738417",[2785.96,3649.31]),("170185718",[3508.62]),("387107961",[4201.55,4202.39]),("176615103",[1475.43]),("187261476",[2917.72]),("430002604",[2843.36]),("431878376",[3691.96])]
dips=dict(T)
def q(tic):
    req={"service":"Mast.Caom.Filtered","format":"json","pagesize":5000,"params":{"columns":"provenance_name,sequence_number,t_exptime,t_min,t_max,dataURL,obs_id,target_name","filters":[{"paramName":"target_name","values":[tic]},{"paramName":"dataproduct_type","values":["timeseries"]}]}}
    for k in range(5):
        try:
            r=requests.post(URL,data={"request":json.dumps(req)},timeout=180)
            if r.status_code==200:
                j=r.json(); return j
            print("http",tic,r.status_code,flush=True)
        except Exception as e: print("err",repr(e)[:100])
        time.sleep(5*(k+1))
    return None
for tic,tts in T:
    p=OUT/f"products_{tic}.csv"
    if p.exists() and p.stat().st_size>1000:
        d=pd.read_csv(p)
    else:
        j=q(tic)
        rows=[]
        for x in (j or {}).get("data",[]) or []:
            u=str(x.get("dataURL",""))
            if x.get("provenance_name") in ("SPOC","TESS-SPOC","QLP") and u.endswith(".fits"):
                rows.append(dict(tic=tic,provenance=str(x.get("provenance_name")),sector=int(x["sequence_number"]),exptime=float(x.get("t_exptime") or 0),tmin=float(x.get("t_min") or 0),tmax=float(x.get("t_max") or 0),dataURL=u,filename=u.split("/")[-1]))
        d=pd.DataFrame(rows); d.to_csv(p,index=False)
        print(tic,"new rows",len(d),"json data",len((j or {}).get("data",[]) or []),flush=True)
    if len(d)==0: print(tic,"EMPTY"); continue
    for c in ["tmin","tmax"]: d[c]=pd.to_numeric(d[c],errors="coerce")
    # MJD -> BTJD: BTJD = MJD - 57000 (JD=MJD+2400000.5; 2457000)
    d["tmin_btjd"]=d.tmin-57000.0; d["tmax_btjd"]=d.tmax-57000.0
    cov=[]
    for tt in tts:
        m=d[(d.tmin_btjd-0.15<=tt)&(d.tmax_btjd+0.15>=tt)]
        cov.append((tt,sorted(m.sector.unique().tolist()),sorted(m.provenance.unique().tolist())))
    print(tic,"products",len(d),"sectors",sorted(d.sector.unique().tolist()),"tspan",round(d.tmin_btjd.min(),1),round(d.tmax_btjd.max(),1),"dips",cov,flush=True)
