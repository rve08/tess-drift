import pandas as pd, numpy as np
from astropy.time import Time
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv")
P,T0=3.1632004,1494.18614
d["btjd"]=d.g_obs_time-1802.5
d["ph"]=((d.btjd-T0)/P)%1
d["year"]=Time(d.btjd+2457000,format="jd").decimalyear
d["dmG"]=-2.5*np.log10(d.g_flux/np.nanmedian(d.g_flux))
d=d.sort_values("btjd")
print(d[["btjd","year","ph","g_flux","g_flux_error","bp_flux","rp_flux"]].to_string(index=False,float_format=lambda x:f"{x:.4f}"))
