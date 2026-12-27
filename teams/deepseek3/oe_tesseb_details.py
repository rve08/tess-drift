import pandas as pd, numpy as np, requests,re, pathlib, time
v36=pd.read_csv("cache/odd_eclipses/scanangle_vari_eb_all.csv",dtype={"source_id":str})
m10=pd.read_csv("cache/odd_eclipses/scanangle_tesseb_matches.csv",dtype={"GAIA":str,"ID":str})
print("TESS EB matched10 in vari36:",len(set(m10.GAIA)&set(v36.source_id)))
print("new TESS EB not vari:",len(set(m10.GAIA)-set(v36.source_id)))
for f in ["data/pilot.csv","data/extended.csv"]:
    d=pd.read_csv("../../"+f,dtype={"tic":str}); s=set(d.tic)
    sub=m10[m10.ID.isin(s)]; print(f,"matches in TESS EB10",len(sub))
# pilot/extended vs all 5050 TIC
tis=pd.read_csv("cache/odd_eclipses/scanangle_tics.csv",dtype={"ID":str,"GAIA":str})
for f in ["data/pilot.csv","data/extended.csv"]:
    d=pd.read_csv("../../"+f,dtype={"tic":str}); print(f,"overlap with 5071 TIC rows",len(d[d.tic.isin(set(tis.ID))]))
print(m10[["ID","GAIA","Tmag"]].to_string(index=False))
# fetch pages for the 10 TIC
out=pathlib.Path("cache/odd_eclipses/tesseb_pages"); out.mkdir(exist_ok=True)
for tic in m10.ID:
    p=out/f"{tic}.html"
    if not p.exists() or p.stat().st_size<2000:
        r=requests.get(f"https://tessebs.villanova.edu/{int(tic):010d}",timeout=60); print(tic,r.status_code,len(r.text),flush=True)
        p.write_text(r.text,encoding="utf-8")
        time.sleep(0.5)
