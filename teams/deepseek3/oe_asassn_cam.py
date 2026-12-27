import pandas as pd, numpy as np
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines(); h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)].copy(); q["t"]=q.bjd-2457000
print(q.groupby(["band","camera"]).agg(n=("mag","size"),med=("mag","median"),std=("mag","std"),first=("t","min"),last=("t","max"),merr=("mag_err","median")).to_string())
print("fields",q.groupby(["band","field"]).size().to_dict())
print("curve",q.groupby(["band","curve"]).size().to_dict())
