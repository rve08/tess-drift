import numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic,P,times in [("430002604",17.408584,[2825.95,2834.66,2843.36,2852.06,2860.77,2869.47,2878.18,1746.62,1755.32,1763.18]),("176615103",33.777925,[1475.43,1475.43+16.889,1475.43+33.778,1475.43+33.778+16.889,2218.54,2226.0,2252.3,4008.77,4025.66,4042.55])]:
 print("\n==",tic)
 for td in times:
  for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
   z=np.load(f);t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];fl=fl[g];y=fl/np.nanmedian(fl)
   sel=np.abs(t-td)<.05; base=(np.abs(t-td)>.5)&(np.abs(t-td)<1.5)
   if sel.sum()>0 and base.sum()>0:
    med=np.median(y[base]); depth=1-np.mean(y[sel])/med; err=np.std(y[base])/np.sqrt(sel.sum())/med
    print(" ",round(td,2),f.stem,"n",int(sel.sum()),"depth",round(float(depth),4),"z",round(float(depth/err),1))
