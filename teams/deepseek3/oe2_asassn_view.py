import pandas as pd, numpy as np, pathlib
D=pathlib.Path("cache/odd_eclipses/scanangle/asassn")
for p in sorted(D.glob("asassn_*.csv")):
    lines=open(p,encoding="utf8",errors="replace").read().splitlines(); hi=next(i for i,l in enumerate(lines) if not l.startswith("#"))
    d=pd.read_csv(p,skiprows=hi,comment="#")
    n=len(d); clean=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&np.isfinite(d.mag_err)&(d.mag_err>0)]
    print(p.stem, "rows",n,"clean",len(clean),"bands",clean.band.value_counts().to_dict(),"range",round(clean.bjd.min()-2457000,0),round(clean.bjd.max()-2457000,0),"med mag",round(clean.mag.median(),2),"mederr",round(clean.mag_err.median(),3))
