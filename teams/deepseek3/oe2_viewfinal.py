import pandas as pd
d=pd.read_csv("scanangle_orbits.csv",dtype={"source_id":str})
cols=["source_id","tic","tmag","P_outer","K_km_s","e","P_pair","ratio","A_lt_expected_s","other_outer_orbits","in_our_list","TESS_nblocks","TESS_dchi2","TESS_A","TESS_p_fair","ASASSN_nblocks","ASASSN_dchi2","ASASSN_A","ASASSN_p_fair","combined_dchi2","combined_A"]
print(d[cols].to_string(index=False))
print(d[["source_id","final_verdict"]].to_string(index=False))
