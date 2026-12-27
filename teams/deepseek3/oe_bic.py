import pandas as pd, numpy as np
s=pd.read_csv("cache/odd_eclipses/fit_results.csv"); h=pd.read_csv("cache/odd_eclipses/fit_harm_results.csv")
m=s.merge(h,on=["dataset","sector"],suffixes=("_s","_h"))
m["dBIC_harm_minus_simple"]=m.n_used*np.log((m.rms_resid/m.rms)**2)+4*np.log(m.n_used)
print(m[["dataset","sector","n_used","rms_resid","rms","dBIC_harm_minus_simple"]].to_string(index=False))
# trends harm by dataset on available sectors
for ds in ["cut_r1.5","cut_r2.5","QLP","TARS"]:
    d=h[h.dataset==ds].sort_values("sector"); print("==",ds)
    print(d[["sector","depth_p","depth_s","fwhm_p_h","fwhm_s_h"]].to_string(index=False))
