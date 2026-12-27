import pandas as pd, numpy as np
p="cache/odd_eclipses/asassn/asassn_47522728_lc.csv"
raw=open(p,encoding="utf8",errors="replace").read().splitlines()
print(raw[:8])
h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
df=pd.read_csv(p,skiprows=h)
print(df.shape); print(list(df.columns)); print(df.head(3).to_string())
print(df.band.value_counts().to_dict() if "band" in df.columns else "")
for c in ["bjd","time","hjd","jd","t"]:
    if c in df.columns: print(c,df[c].min(),df[c].max())
print(df.describe().T.head(15).to_string())
