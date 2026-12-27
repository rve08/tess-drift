import requests,json,pandas as pd,time
URL="https://mast.stsci.edu/api/v0/invoke"
def post(req):
    for k in range(4):
        try:
            r=requests.post(URL,data={"request":json.dumps(req)},timeout=180)
            if r.status_code==200: return r.json()
        except Exception as e: print("err",repr(e)[:80])
        time.sleep(3)
    return {}
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
for _,row in u.iterrows():
    tic=row.tic
    if pd.notna(tic) and str(tic) not in ["457671987","285339013"]: continue
    ra,dec=row.ra,row.dec
    if pd.isna(ra):
        # Gaia source query
        r=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":f"SELECT source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id={row.source_id}"},timeout=300)
        print("gaia coords",r.text[:300]); 
        try:
            dd=pd.read_csv(io.StringIO(r.text)); ra=dd.ra.iloc[0]; dec=dd.dec.iloc[0]
        except Exception as e: print("coord err",e); continue
    print("cone for",row.source_id,tic,ra,dec)
    req={"service":"Mast.Caom.Cone","format":"json","pagesize":500,"params":{"ra":float(ra),"dec":float(dec),"radius":0.02}}
    j=post(req); print("rows",len(j.get("data",[])))
    d=pd.DataFrame(j.get("data",[]))
    if len(d):
        d.to_csv(f"cache/odd_eclipses/scanangle/cone_{row.source_id}.csv",index=False)
        if "provenance_name" in d: print(d.provenance_name.value_counts().to_dict())
        cols=[c for c in ["target_name","provenance_name","sequence_number","dataURL","dataproduct_type","t_exptime","distance"] if c in d.columns]
        print(d[cols].to_string()[:2500])
