import pandas as pd, numpy as np
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines()
h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
print("quality top",d.quality.value_counts().head(12).to_dict())
print("detected",d.detected.value_counts().to_dict())
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)&np.isfinite(d.mag_err)&(d.mag_err>0)].copy()
q["t"]=q.bjd-2457000
q["year"]=pd.to_datetime(q.bjd,origin="julian").dt.year if False else (2010+(q.bjd-2455197.5)/365.25).astype(int)
P,T0=3.1632004,1494.18614
q["ph"]=((q.t-T0)/P)%1
d0=np.minimum(q.ph,1-q.ph); ds=np.abs(q.ph-0.5)
q["near_p"]=d0<0.03; q["near_s"]=ds<0.03
print("clean",len(q),"bands",q.band.value_counts().to_dict(),"time range",q.t.min(),q.t.max(),"year range",q.year.min(),q.year.max())
print(q.groupby(["year","band"]).size().to_string())
print("\nnear primary per year/band:")
print(q.groupby(["year","band"]).near_p.sum().to_string())
print("\nnear secondary per year/band:")
print(q.groupby(["year","band"]).near_s.sum().to_string())
print("\nmedian mag_err per band",q.groupby("band").mag_err.median().to_dict())
print("\nper band year median mags:")
print(q.groupby(["band","year"]).mag.agg(["count","median","std"]).to_string())
