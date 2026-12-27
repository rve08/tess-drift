import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/scanangle/oc_asassn.csv",dtype={"tic":str})
for tic in ["426146826","468997317","32304746","308788307","335507142","256104652","457671987","4975297","358550446","5707814865541020416"]:
    g=d[d.tic==tic].sort_values("t_centre"); print("\n==",tic); print(g[["block_id","t_centre","delay_s","delay_err_s","n_points","chi2red","bands","Ks"]].to_string(index=False,float_format=lambda x:f"{x:.1f}"))
