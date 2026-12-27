import numpy as np, sys
sys.path.insert(0,'.')
from oe_lib import load_dataset, fit_sector, model, P_FID
rec=load_dataset("cut_r1.5",7); t=rec["t"]; y=rec["flux"]/np.median(rec["flux"])
out,res=fit_sector(t,y,rec["texp"]); th=res.x
print("tmid",out["tmid"],"T_p",th[6],"T_s",th[7],"dp",th[2]/th[0],"ds",th[4]/th[0])
r=y-model(th,t,rec["texp"],out["tmid"])
ph=((t-th[6])/P_FID)%1
nb=50; bi=(ph*nb).astype(int); cnt=np.bincount(bi,minlength=nb); mm=np.bincount(bi,weights=r,minlength=nb)/np.maximum(cnt,1)
print("phase_bin residual means:")
for k in range(nb): print(f"{k:2d} {(k+.5)/nb:.2f} {mm[k]:+.4f} cnt{cnt[k]}")
print("rms",r.std(),"raw std",y.std(),"data minus const", (y-y.mean()).std())
# compare with model evaluated at data; print around phase 0
print("min r",r.min(),"max",r.max())
# check if LS freq from astropy maybe misused due to fit_mean=False and freq returned...
from astropy.timeseries import LombScargle
ls=LombScargle(t,r,fit_mean=False,center_data=True); f,p=ls.autopower(minimum_frequency=.1,maximum_frequency=5,samples_per_peak=5,method='fast')
print("top periods",1/f[np.argsort(p)[-5:]],p[np.argsort(p)[-5:]])
