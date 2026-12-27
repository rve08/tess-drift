import numpy as np,pathlib
from scipy.ndimage import median_filter,uniform_filter1d
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic in ["430002604","176615103"]:
 print("\n==",tic)
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f);t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];y=fl[g]/np.nanmedian(fl[g])
  # detrend by 1-day median filter then 5pt smooth
  base=median_filter(y,size=min(201,len(y)//2*2-1)); yd=y/base
  sm=uniform_filter1d(yd,size=5); dep=1-sm
  idx=np.argsort(dep)[::-1]; chosen=[]
  for i in idx:
   if dep[i]<0.004: break
   if t[i]-t.min()<0.7 or t.max()-t[i]<0.7: continue
   if all(abs(t[i]-t[j])>0.4 for j in chosen): chosen.append(i)
   if len(chosen)>=15: break
  print(f.stem,"std",round(float(np.std(yd)),4),[(round(float(t[i]),2),round(float(dep[i]),4)) for i in chosen[:12]])
