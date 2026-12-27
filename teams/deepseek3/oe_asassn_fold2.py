import pandas as pd, numpy as np
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines(); h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)].copy(); q["t"]=q.bjd-2457000
P,T0=3.16320079,1494.186042
for band in ["g","V"]:
    for cam,b in q[q.band==band].groupby("camera"):
        if len(b)<100: continue
        b=b.copy(); b["dm"]=b.mag-b.mag.median(); b["ph"]=((b.t-T0)/P)%1
        nb=100; bi=(b.ph*nb).astype(int); med=np.array([np.median(b.dm.values[bi==k]) if (bi==k).sum()>=3 else np.nan for k in range(nb)])
        # central phase bins 0-0.02 (idx 0-1,98-99), secondary around .5 (48-51)
        p0=np.nanmin(med[[0,1,2,97,98,99]]); s0=np.nanmin(med[47:53]);
        print(band,cam,len(b),"primary dm min",round(p0,3),"secondary dm min",round(s0,3),"ph of min",round((np.nanargmin(med)+.5)/nb,3))
