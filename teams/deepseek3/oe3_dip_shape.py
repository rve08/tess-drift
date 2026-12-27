import numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic,sec,td in [("430002604",56,2843.36),("176615103",6,1475.43)]:
 z=np.load(D/"phot"/f"{tic}_s{sec:04d}_r1.5.npz");t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];fl=fl[g];y=fl/np.nanmedian(fl)
 print("\n",tic,"n",len(t),"tspan",t.min(),t.max(),"median",np.median(y),"std",np.std(y))
 sel=np.abs(t-td)<0.5
 # print binned by 0.02d around dip
 for off in np.arange(-0.5,0.51,0.05):
  m=np.abs(t-(td+off))<0.025
  if m.sum(): print(f"{off:+.2f}n{m.sum()} med{np.median(y[m]):.4f} min{y[m].min():.4f}")
