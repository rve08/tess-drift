import numpy as np,pandas as pd,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic in ["176615103","430002604"]:
 print("==",tic)
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f); t=z["t"];fl=z["flux"];q=z["quality"].astype(int); good=(q==0)&np.isfinite(fl); t=t[good];y=fl[good]/np.nanmedian(fl[good])
  # smooth over 5 points centered, then find min rolling mean and contiguous intervals below -0.01
  from scipy.ndimage import uniform_filter1d
  sm=uniform_filter1d(y,size=5)
  i=np.argmin(sm); med=np.median(sm)
  # find deepest point and depth
  print(f.stem,"n",len(y),"rolling min t",round(t[i],2),"depth",round(1-med if False else 1-sm[i],4),"ndip pts<-0.01",int((sm<med-0.01).sum()),"med",round(med,4))
  # print around min +/- .5d
  sel=np.abs(t-t[i])<.15
  if sel.sum(): print("    near min t range",round(t[sel].min(),2),round(t[sel].max(),2),"minflux",round(y[sel].min(),3))
