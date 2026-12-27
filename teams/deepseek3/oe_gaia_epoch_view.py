import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv")
print(d.shape)
print(d[["g_n_obs","g_obs_time","g_flux","g_flux_error","g_mag","bp_flux","bp_flux_error","bp_mag","rp_flux","rp_flux_error","rp_mag"]].describe().T.to_string())
print("time range",d.g_obs_time.min(),d.g_obs_time.max(),"-> BTJD",d.g_obs_time.min()-1802.5,d.g_obs_time.max()-1802.5)
for c in ["transit_acq_flags","transit_proc_flags","phot_ccd_proc_flags","xp_ccd_info_flags"]:
    print(c, d[c].value_counts().head(12).to_dict())
print("g_n_obs", d.g_n_obs.value_counts().to_dict())
print("rows with g flux nan",d.g_flux.isna().sum(),"bp",d.bp_flux.isna().sum(),"rp",d.rp_flux.isna().sum())
print(d[["g_obs_time","g_flux","g_flux_error","bp_flux","bp_flux_error","rp_flux","rp_flux_error","g_n_obs"]].to_string())
