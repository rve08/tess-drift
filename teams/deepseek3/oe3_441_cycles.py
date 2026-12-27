import numpy as np,pathlib
from scipy.ndimage import uniform_filter1d
D=pathlib.Path("cache/odd_eclipses/seven_dips"); tic="441738417"; P=0.676581
for sec in [54,86]:
 z=np.load(D/"phot"/f"{tic}_s{sec:04d}_r1.5.npz"); t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];fl=fl[g];y=fl/np.nanmedian(fl)
 sm=uniform_filter1d(y,size=5); dep=1-sm
 # primary phase .287, secondary .765 from earlier
 for nm,ph in [("prim",.287),("sec",.765)]:
  # for each cycle, find min in window +-0.05 phase around center
  cyc=np.floor(t/P - ph + .5).astype(int)
  out=[]
  for c in np.unique(cyc):
   m=(cyc==c)&(np.abs(((t/P-ph-c+0.5)%1)-0.5)<0.05)
   if m.sum()>3: out.append((round(float(np.mean(t[m])),1),round(float(dep[m].max()),3)))
  print(sec,nm,"ncycles",len(out),"depths",out[:50])
