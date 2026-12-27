import requests, pathlib, re, numpy as np, pandas as pd
p=pathlib.Path("cache/odd_eclipses/lit/vsx_all.tsv")
p.parent.mkdir(parents=True,exist_ok=True)
if not p.exists() or p.stat().st_size<1e7:
    r=requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-out.all",timeout=300)
    print(r.status_code,len(r.content)); p.write_bytes(r.content)
print("size",p.stat().st_size)
# parse header: find line starting with '#Column' or the column header after '#'
raw=p.read_text(encoding="utf-8",errors="replace").splitlines()
cols=None; data=[]
for i,l in enumerate(raw):
    if l.startswith("#Column"): print(l[:500])
    if l.startswith("#") and "RAJ2000" in l and "DEJ2000" in l:
        print("colheaderline",l[:300])
    if not l.startswith("#") and ("RAJ2000" in l or "DEJ2000" in l) and cols is None:
        cols=l.split("\t"); print("cols",cols[:20]); start=i+1; break
print("ncols",len(cols) if cols else None)
df=pd.read_csv(p,sep="\t",skiprows=start if cols else 0,comment="#",low_memory=False)
print(df.shape, list(df.columns)[:15])
print(df.head(2).to_string()[:800])
ra=float(df["RAJ2000"]); dec=float(df["DEJ2000"])
m=(abs(ra-114.79744)<0.01)&(abs(dec+1.87145)<0.01)
print("nearby rows",m.sum()); print(df[m].to_string()[:3000])
if m.sum(): df[m].to_csv("cache/odd_eclipses/lit/vsx_near.csv",index=False)
