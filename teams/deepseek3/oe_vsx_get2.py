import requests,time,pathlib,pandas as pd,numpy as np
r=requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-out=Name,Type,Period,RAJ2000,DEJ2000",timeout=180)
print(r.status_code,len(r.content),r.text[:200].encode("ascii","replace").decode().replace("\n"," "))
if len(r.content)>10000:
    p=pathlib.Path("cache/odd_eclipses/lit/vsx_all.tsv"); p.write_bytes(r.content)
    # parse header
    lines=r.text.splitlines(); hdr=[i for i,l in enumerate(lines) if l.startswith("Name\t") or (not l.startswith("#") and "RAJ2000" in l)]
    print("hdr",hdr[:3]); 
    if hdr:
        df=pd.read_csv(p,sep="\t",skiprows=hdr[0],comment="#",low_memory=False)
        df["RAJ2000"]=pd.to_numeric(df["RAJ2000"],errors="coerce"); df["DEJ2000"]=pd.to_numeric(df["DEJ2000"],errors="coerce")
        m=(abs(df.RAJ2000-114.79744)<0.02)&(abs(df.DEJ2000+1.87145)<0.02)
        print("near",m.sum()); print(df[m].to_string()[:3000])
        df[m].to_csv("cache/odd_eclipses/lit/vsx_near.csv",index=False)
