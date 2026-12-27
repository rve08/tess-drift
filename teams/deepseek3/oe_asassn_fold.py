import pandas as pd, numpy as np
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines(); h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)].copy(); q["t"]=q.bjd-2457000
P,T0=3.16320079,1494.186042
for band in ["g","V"]:
    b=q[q.band==band]; ph=((b.t-T0)/P)%1
    nb=50; bi=(ph*nb).astype(int); med=np.array([np.median(b.mag.values[bi==k]) if (bi==k).any() else np.nan for k in range(nb)])
    print(band,"n",len(b),"min bins",[(round((k+.5)/nb,2),round(med[k]-np.nanmedian(med),3)) for k in np.argsort(med)[:8]])
    # phase of min
    print("   out-of-eclipse median",round(np.nanmedian(b.mag),3),"minimum mag",round(np.nanmin(b.mag),3),"deep bins mag",np.round(med,2))
