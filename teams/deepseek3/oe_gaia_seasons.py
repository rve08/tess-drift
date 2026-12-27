import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv")
P,T0=3.1632004,1494.18614
d["btjd"]=d.g_obs_time-1802.5
d["ph"]=((d.btjd-T0)/P)%1
d["year"]=(2010+(d.g_obs_time)/365.25).astype(int)  # g_obs_time days since 2010-01-01
# wait g_obs_time is BJD-2455197.5 = days since 2010-01-01, so decimal year=2010+g_obs_time/365.25
d["year"]=(2010+d.g_obs_time/365.25).astype(int)
d["d0"]=np.minimum(d.ph,1-d.ph); d["ds"]=np.abs(d.ph-0.5)
d["oot"]=(d.d0>0.035)&(d.ds>0.035)
for c in ["g_mag","bp_mag","rp_mag"]: pass
print("all n",len(d),"oot n",int(d.oot.sum()))
print(d.groupby("year").agg(n=("g_mag","size"),n_oot=("oot","sum"),tmin=("btjd","min"),tmax=("btjd","max")).to_string())
print("\nmedian ALL and OOT per year:")
for yr,g in d.groupby("year"):
    o=g[g.oot]
    print(yr,"all n",len(g),"oot n",len(o),
          "G",round(g.g_mag.median(),4),"BP",round(g.bp_mag.median(),4),"RP",round(g.rp_mag.median(),4),
          "| OOT G",round(o.g_mag.median(),4),"BP-RP",round((o.bp_mag-o.rp_mag).median(),4),"G-RP",round((o.g_mag-o.rp_mag).median(),4),"BP-G",round((o.bp_mag-o.g_mag).median(),4))
print("\noot color std per year")
for yr,g in d[d.oot].groupby("year"):
    print(yr,"n",len(g),"std G",round(g.g_mag.std(),3),"std BP-RP",round((g.bp_mag-g.rp_mag).std(),3),"sem BP-RP",round((g.bp_mag-g.rp_mag).std()/np.sqrt(len(g)),3))
# also remove bright outliers? print eclipse rows
print("\nin-eclipse rows:")
print(d[(d.d0<.035)|(d.ds<.035)][["btjd","year","ph","g_flux","g_mag","bp_mag","rp_mag"]].to_string(index=False))
