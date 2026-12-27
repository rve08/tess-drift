import pandas as pd, numpy as np
r=pd.read_csv("cache/odd_eclipses/asassn/asassn_yeardepth.csv")
print(r[["band","year","n","b0","e_b0","slope_per_d","amp_rot","depth_p","depth_s"]].to_string(index=False))
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines(); h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)].copy(); q["t"]=q.bjd-2457000
P,T0=3.16320079,1494.186042
g=q[q.band=="g"].copy(); g["ph"]=((g.t-T0)/P)%1; g["f"]=10**(-.4*(g.mag-g.mag.median()))
for lo,hi in [(-.005,.005),(-.01,.01),(-.02,.02),(.2,.4)]:
    m=(np.minimum(g.ph,1-g.ph)>=max(lo,0)) if False else 0
sel=np.minimum(g.ph,1-g.ph)<.005
print("g centre n",sel.sum(),"mean flux",g.f[sel].mean(),"median",g.f[sel].median())
selo=(g.ph>.2)&(g.ph<.4); print("oot mean",g.f[selo].mean(),"median",g.f[selo].median())
print("by year in-centre")
g["inp"]=np.minimum(g.ph,1-g.ph)<.008
print(g.groupby("year").inp.sum())
