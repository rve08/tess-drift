import numpy as np,pandas as pd,pathlib
from astropy.timeseries import LombScargle
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic in ["441738417","170185718","387107961","176615103","187261476","430002604","431878376"]:
 ts=[];ys=[]
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f);t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];y=fl[g]/np.nanmedian(fl[g]);ts.append(t);ys.append(y)
 t=np.concatenate(ts);y=np.concatenate(ys); y=y-np.median(y)
 # clip extreme >95? no
 ls=LombScargle(t,y,fit_mean=True,center_data=True)
 f,pow=ls.autopower(minimum_frequency=1/50,maximum_frequency=5.0,samples_per_peak=5,method="fast")
 # top periods separated
 idx=np.argsort(pow)[::-1]; chosen=[]
 for i in idx:
  if all(abs(1/f[i]-1/f[j])/1>1e-4 for j in chosen): chosen.append(i)
  if len(chosen)>=5: break
 print("\n",tic,"N",len(t),"range",round(t.min(),1),round(t.max(),1),"top",[(round(1/f[i],5),round(float(pow[i]),3),round(float(ls.false_alarm_probability(pow[i])),5)) for i in chosen])
