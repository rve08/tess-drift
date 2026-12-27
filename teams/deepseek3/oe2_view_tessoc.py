import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str,"source_id":str})
print(d.columns)
print(d[["tic","sector","t_centre","delay_s","delay_err_s","n_points","chi2red","prov"]].to_string(index=False))
print("\nper star")
for tic,g in d.groupby("tic"):
 print(tic,len(g),"sectors",list(g.sector),"P from sample")
 u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str})
 P=float(u[u.tic==tic].P_pair.iloc[0]); print("   Psec",round(P*86400,1),"delays",np.round(g.delay_s.values,1),"range",round(g.delay_s.max()-g.delay_s.min(),1))
