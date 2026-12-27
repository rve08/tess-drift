import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv")
P,T0=3.1632004,1494.18614
t=d.g_obs_time.values-1802.5
ph=((t-T0)/P)%1
d["btjd"]=t; d["ph"]=ph
for band,ff,fe in [("G","g_flux","g_flux_error"),("BP","bp_flux","bp_flux_error"),("RP","rp_flux","rp_flux_error")]:
    d["med_"+band]=np.nanmedian(d[ff]) if band=="G" else np.nanmedian(d[ff])
d["dmG"]= -2.5*np.log10(d.g_flux/np.nanmedian(d.g_flux))
d["phase_to_0"]=np.minimum(ph,1-ph)
d["phase_to_05"]=np.abs(ph-0.5)
print("eclipse transits (within 0.06 of 0 or 0.5):")
sel=d[(d.phase_to_0<0.06)|(d.phase_to_05<0.06)].sort_values("btjd")
print(sel[["btjd","ph","g_flux","g_flux_error","bp_flux","rp_flux","g_n_obs"]].to_string(index=False,float_format=lambda x:f"{x:.4f}"))
print("\nall phase near 0 sorted:")
print(d.sort_values("phase_to_0")[["btjd","ph","g_flux","g_flux_error","g_n_obs"]].head(15).to_string(index=False))
print("all phase near .5:")
print(d.sort_values("phase_to_05")[["btjd","ph","g_flux","g_flux_error","g_n_obs"]].head(12).to_string(index=False))
