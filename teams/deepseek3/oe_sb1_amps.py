import pandas as pd, numpy as np
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
AU_DAY=173.144632674; K_AU=86400/149597870.7
u["K_AUday"]=u.K*K_AU
u["A_lt_s"]=u.K_AUday*u.P_outer*np.sqrt(1-u.ecc**2)/(2*np.pi*AU_DAY)*86400
u["ratio"]=u.P_outer/u.P_pair
print(u.sort_values("A_lt_s",ascending=False)[["source_id","tic","pair_source","P_outer","P_outer_err","K","sig","ecc","P_pair","ratio","A_lt_s"]].to_string(index=False))
