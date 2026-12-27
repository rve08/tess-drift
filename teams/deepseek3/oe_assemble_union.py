import pandas as pd, numpy as np
# assemble union 11
A=pd.read_csv("cache/odd_eclipses/scanangle_eb_join.csv",dtype={"source_id":str}).copy()
A["pair_source"]="GaiaDR4_EB"; A["P_pair"]=1/A.frequency; A["P_outer"]=A.period
B=pd.read_csv("cache/odd_eclipses/scanangle_tesseb_matches.csv",dtype={"GAIA":str,"ID":str}).drop_duplicates("GAIA")
d=pd.read_csv("cache/odd_eclipses/tesseb_matches_parsed.csv",dtype={"tic":str})
pr=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})
B=B.merge(d,left_on="ID",right_on="tic",how="left")
B=B[B.period/B.P_pair>20].copy()
print(B[["ID","GAIA","period","P_pair","ratio","Tmag"]].to_string(index=False))
# build union table
pro=pr[["source_id","period","period_error","semi_amplitude_primary","significance","gof","efficiency","flags","rv_n_obs_primary","rv_n_good_obs_primary","eccentricity","arg_periastron","t_periastron","subtype","original_solution_types"]].copy()
for c in pro.columns:
    if c!="source_id": pro[c]=pd.to_numeric(pro[c],errors="coerce") if c in ["period","period_error","semi_amplitude_primary","significance","gof","efficiency","rv_n_obs_primary","rv_n_good_obs_primary","eccentricity","arg_periastron","t_periastron"] else pro[c]
# A IDs in pro
A=A.merge(pro,on="source_id",how="left").rename(columns={"period":"P_outer_scan"})
A=A[["source_id","P_outer_scan","period_error","semi_amplitude_primary","significance","gof","efficiency","flags","rv_n_obs_primary","rv_n_good_obs_primary","eccentricity","arg_periastron","t_periastron","subtype","original_solution_types","period","P_pair"]]
A=A.rename(columns={"period":"P_outer_scan_x","source_id":"gaia"})
print("A cols",A.columns.tolist(),len(A))
