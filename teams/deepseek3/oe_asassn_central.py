import pandas as pd, numpy as np
raw=open("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",encoding="utf8",errors="replace").read().splitlines(); h=[i for i,l in enumerate(raw) if not l.startswith("#")][0]
d=pd.read_csv("cache/odd_eclipses/asassn/asassn_47522728_lc.csv",skiprows=h)
q=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)&(d.mag>0)].copy(); q["t"]=q.bjd-2457000; q["year"]=(2010+(q.bjd-2455197.5)/365.25).astype(int)
P,T0=3.16320079,1494.186042
q["ph"]=((q.t-T0)/P)%1
for band in ["g","V"]:
 b=q[q.band==band].copy()
 for yr,g in b.groupby("year"):
   if len(g)<30: continue
   g=g.copy(); g["f"]=10**(-.4*(g.mag-g.mag.median()))
   for name,sel in [("centre_p",(np.minimum(g.ph,1-g.ph)<.011)),("sec",(np.abs(g.ph-.5)<.011)),("oot",(np.minimum(g.ph,1-g.ph)>.05)&(np.abs(g.ph-.5)>.05))]:
      pass
   fp=g.f[g.ph<.011].mean(); fs=g.f[np.abs(g.ph-.5)<.011].mean(); fo=g.f[(np.minimum(g.ph,1-g.ph)>.05)&(np.abs(g.ph-.5)>.05)]
   # maybe include wrap around phase<.011 misses .99; use circular
   mp=np.minimum(g.ph,1-g.ph)<.011
   print(band,yr,"n",len(g),"np",int(mp.sum()),"ns",int((np.abs(g.ph-.5)<.011).sum()),"dp=",round(1-g.f[mp].mean()/fo.mean(),3),"ds=",round(1-g.f[np.abs(g.ph-.5)<.011].mean()/fo.mean(),3),"oot_std",round(fo.std(),3))
