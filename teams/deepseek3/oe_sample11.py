import pandas as pd, numpy as np
pr=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})
num=["period","period_error","semi_amplitude_primary","significance","gof","efficiency","rv_n_obs_primary","rv_n_good_obs_primary","eccentricity","arg_periastron","t_periastron","conf_spectro_period"]
for c in num: pr[c]=pd.to_numeric(pr[c],errors="coerce")
pr=pr.rename(columns={"period":"P_outer","period_error":"P_outer_err","semi_amplitude_primary":"K",
                       "significance":"sig","eccentricity":"ecc","arg_periastron":"argperi","t_periastron":"tperi",
                       "rv_n_obs_primary":"rv_n_obs","rv_n_good_obs_primary":"rv_n_good"})
pr=pr[["source_id","P_outer","P_outer_err","K","sig","gof","efficiency","rv_n_obs","rv_n_good","ecc","argperi","tperi","subtype","conf_spectro_period","flags","original_solution_types"]]
tic=pd.read_csv("cache/odd_eclipses/scanangle_tics.csv",dtype={"GAIA":str,"ID":str})[["GAIA","ID","ra","dec","Tmag","Teff","logg","contratio"]].drop_duplicates("GAIA").set_index("GAIA")
Aeb=pd.read_csv("cache/odd_eclipses/scanangle_eb_join.csv",dtype={"source_id":str})
A=pr.merge(Aeb[["source_id","frequency","derived_primary_ecl_depth","derived_secondary_ecl_depth","sample_classification","derived_primary_ecl_phase","derived_primary_ecl_duration","derived_secondary_ecl_phase","derived_secondary_ecl_duration","reduced_chi2"]],on="source_id",how="inner")
A["pair_source"]="GaiaDR4_vari_EB"; A["P_pair"]=1/A.frequency; A["P_pair_err"]=np.nan; A["ratio"]=A.P_outer*A.frequency
A=A.rename(columns={"derived_primary_ecl_depth":"depth1","derived_secondary_ecl_depth":"depth2","sample_classification":"ecl_class"})
m10=pd.read_csv("cache/odd_eclipses/scanangle_tesseb_matches.csv",dtype={"GAIA":str,"ID":str}).drop_duplicates("GAIA")
d=pd.read_csv("cache/odd_eclipses/tesseb_matches_parsed.csv",dtype={"tic":str})
B=m10[["GAIA","ID","Tmag"]].rename(columns={"GAIA":"source_id"}).merge(d,left_on="ID",right_on="tic",how="left")
B=B.merge(pr,on="source_id",how="left")
B=B[B.P_outer/B.P_pair>20].copy()
B["pair_source"]="Villanova_TESS_EB"; B["P_pair_err"]=B.sigma_P_pair; B["ratio"]=B.P_outer/B.P_pair
B["depth1"]=np.nan; B["depth2"]=np.nan; B["ecl_class"]=np.nan; B["frequency"]=np.nan
allx=pd.concat([A,B],ignore_index=True,sort=False)
# add TIC info
for c in ["tic","ra","dec","Tmag","Teff","logg","contratio"]:
    allx[c]=allx.source_id.map(tic[c] if c!="tic" else tic.ID)
allx["Tmag"]=allx["Tmag_x"].fillna(allx["Tmag_y"]) if "Tmag_x" in allx else allx["Tmag"]
allx=allx.sort_values("sig",ascending=False)
allx.to_csv("cache/odd_eclipses/scanangle_sample.csv",index=False)
print(allx.shape)
print(allx[["source_id","tic","ra","dec","Tmag","pair_source","P_outer","P_outer_err","K","sig","ecc","P_pair","ratio","depth1","depth2"]].to_string(index=False))
