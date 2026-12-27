import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/scanangle/oc_asassn.csv",dtype={"tic":str,"source_id":str})
print(d.shape); print(d.groupby("tic").agg(n=("delay_s","size"),t0=("t_centre","min"),t1=("t_centre","max"),dmin=("delay_s","min"),dmax=("delay_s","max"),errmed=("delay_err_s","median")).to_string())
for tic,g in d.groupby("tic"):
    g=g.sort_values("t_centre"); print(tic, "delays", np.round(g.delay_s.values[:15],0), "errs",np.round(g.delay_err_s.values[:10],1))
