import requests,re,pandas as pd,numpy as np,time,pathlib
out=pathlib.Path("cache/odd_eclipses/tesseb_index"); out.mkdir(parents=True,exist_ok=True)
allrows={}
for pg in range(1,47):
    f=out/f"page{pg}.html"
    if f.exists() and f.stat().st_size>1000: t=f.read_text(encoding="utf-8",errors="replace")
    else:
        for k in range(3):
            try:
                r=requests.get("https://tessebs.villanova.edu/",params={"order_by":"tic","page":pg},timeout=60)
                if r.status_code==200 and len(r.text)>5000: t=r.text; f.write_text(t,encoding="utf-8"); break
            except Exception as e: print("err",pg,repr(e)[:100])
            time.sleep(2)
        else: print("fail",pg); continue
    # parse table rows: anchors numeric
    for m in re.finditer(r'<a href="(\d+)">\s*(\d+)\s*</a>',t):
        tic=m.group(2).lstrip("0") or "0"
        allrows[tic]=m.group(1)
    print(pg,len(allrows),flush=True) if pg%10==0 else None
df=pd.DataFrame({"tic":list(allrows.keys()),"raw":list(allrows.values())}); df.to_csv(out/"tesseb_tics.csv",index=False)
print("TESS EB TICs",len(df))
t=pd.read_csv("cache/odd_eclipses/scanangle_tics.csv",dtype={"ID":str,"GAIA":str})
t["tic"]=t.ID.astype(str)
match=t[t.tic.isin(set(df.tic))]
print("matched TIC rows",len(match),"unique GAIA",match.GAIA.nunique())
match.to_csv("cache/odd_eclipses/scanangle_tesseb_matches.csv",index=False)
print(match[["ID","GAIA","Tmag","Teff","logg","contratio"]].to_string()[:5000])
