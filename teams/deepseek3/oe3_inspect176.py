import numpy as np,pathlib
from scipy.ndimage import uniform_filter1d
D=pathlib.Path("cache/odd_eclipses/seven_dips")
tic="176615103"
for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
 z=np.load(f); t=z["t"];fl=z["flux"];q=z["quality"].astype(int); good=(q==0)&np.isfinite(fl); t=t[good];y=fl[good]/np.nanmedian(fl[good]); sec=int(f.stem.split("_s")[1].split("_")[0])
 # remove slow baseline with rolling median 501 points (~1d at 200s or ~?)
 from scipy.ndimage import median_filter
 base=median_filter(y,size=51 if len(y)>500 else 5)
 y2=y/base
 sm=uniform_filter1d(y2,size=5)
 # top local minima separated by >1 day
 idx=np.argsort(sm); chosen=[]
 for i in idx:
  if all(abs(t[i]-t[j])>1.0 for j in chosen): chosen.append(i)
  if len(chosen)>=6: break
 print(f.stem,"median",round(np.median(y),3),"std",round(np.std(y2),4),"min",round(sm.min(),3))
 for i in chosen: print("  low t",round(t[i],2),"depth",round(1-sm[i],3))
