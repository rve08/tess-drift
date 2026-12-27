import numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for sec in [16,56,57]:
 z=np.load(D/"phot"/f"430002604_s{sec:04d}_r1.5.npz");t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];fl=fl[g];y=fl/np.nanmedian(fl)
 print("\n== s",sec,len(t))
 # median in .25d bins
 edges=np.arange(t.min(),t.max()+.25,.25)
 for a in edges:
  m=(t>=a)&(t<a+.25)
  if m.sum()>3: print(f"{a:.2f}:{np.median(y[m]):.3f}",end=" ")
 print()
