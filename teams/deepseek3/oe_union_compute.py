import pandas as pd, numpy as np
v=pd.read_csv("cache/odd_eclipses/scanangle_vari_eb_all.csv")
j=pd.read_csv("cache/odd_eclipses/scanangle_eb_join.csv")
n=pd.read_csv("cache/odd_eclipses/scanangle_nss_ecl_pair.csv")
print("vari all",len(v),"pass",len(j))
k=n.dropna(subset=["period_pair"]).copy(); k["ratio_n"]=k.period_scan/k.period_pair
kp=k[k.period_pair>0]; kp=kp[kp.ratio_n>20]
print("nss ecl all",len(n),"pass P>20",len(kp)); print(kp[["source_id","period_scan","period_pair","ratio_n","sig_scan"]].to_string())
print("vari 9 in nss pass?",list(j.source_id), "intersection", set(j.source_id)&set(kp.source_id))
u=set(j.source_id)|set(kp.source_id); print("union",len(u),sorted(u))
print("only vari",set(j.source_id)-set(kp.source_id)); print("only nss",set(kp.source_id)-set(j.source_id))
