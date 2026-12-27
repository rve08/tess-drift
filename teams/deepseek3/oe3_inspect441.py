import numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic,sec,td in [("441738417",54,2785.96),("441738417",86,3649.31)]:
 z=np.load(D/"phot"/f"{tic}_s{sec:04d}_r1.5.npz");t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];fl=fl[g];y=fl/np.nanmedian(fl)
 sel=np.abs(t-td)<0.12
 print("\n",tic,sec,"n near",sel.sum(),"min",round(float(y[sel].min()),3),"medianbase",round(float(np.median(y[(np.abs(t-td)>.5)&(np.abs(t-td)<1.5)])),3))
 for tt,yy in zip(t[sel],y[sel]): print(round(tt-td,4),round(yy,3),end=" | ")
 print()
