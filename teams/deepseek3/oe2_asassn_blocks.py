import pandas as pd, numpy as np, pathlib
D=pathlib.Path("cache/odd_eclipses/scanangle/asassn")
for p in sorted(D.glob("asassn_*.csv")):
    lines=open(p,encoding="utf8",errors="replace").read().splitlines(); hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#")
    q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&np.isfinite(d.mag_err)&(d.mag_err>0)&(d.bjd>2457000-365)].copy()
    q["t"]=q.bjd-2457000; q["band"]=q.band.astype(str)
    used=[b for b in ["g","V"] if (q.band==b).sum()>=100]; q=q[q.band.isin(used)]
    kb=np.floor((q.t+365)/50).astype(int); good=[]; anygood=[]
    for k,g in q.groupby(kb):
        if len(g)>=25 and g.band.value_counts().max()>=10: good.append(k)
        if len(g)>=25: anygood.append(k)
    print(p.stem,"used",used,"N",len(q),"blocks50>=25",len(anygood),"strict",len(good),"years",round((q.t.max()-q.t.min())/365,1))
