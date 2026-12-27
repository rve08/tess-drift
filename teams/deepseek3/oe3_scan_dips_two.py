import numpy as np,pathlib
from scipy.ndimage import uniform_filter1d
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic in ["430002604","176615103"]:
 print("\n==",tic)
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f);t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];y=fl[g]/np.nanmedian(fl[g])
  sm=uniform_filter1d(y,size=5); base=np.median(sm); depth=base-sm
  idx=np.argsort(depth)[::-1]; chosen=[]
  for i in idx:
   if depth[i]<0.004: break
   if t[i]-t.min()<1.0 or t.max()-t[i]<1.0: continue
   if all(abs(t[i]-t[j])>0.5 for j in chosen): chosen.append(i)
   if len(chosen)>=10: break
  print(f.stem,[(round(float(t[i]),2),round(float(depth[i]/base),4),int(i)) for i in chosen])
