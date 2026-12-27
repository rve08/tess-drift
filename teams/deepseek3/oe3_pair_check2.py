import numpy as np,pandas as pd,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
def check(tic,P,T0):
 print("\n==",tic,"P",P,"T0",T0)
 allt=[];ally=[];alls=[]
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f); t=z["t"];fl=z["flux"];q=z["quality"].astype(int); good=(q==0)&np.isfinite(fl); t=t[good];y=fl[good]/np.nanmedian(fl[good]); sec=int(f.stem.split("_s")[1].split("_")[0]);
  print(f.stem,"n",len(t),"median",round(float(np.median(y)),3),"p5",round(float(np.percentile(y,1)),3),"min",round(float(y.min()),3),"at",round(float(t[np.argmin(y)]),2))
  # phase based on P and T0
  for n in range(int(np.floor((t.min()-T0)/P)),int(np.ceil((t.max()-T0)/P))+1):
   for off in [0,0.5]:
    tc=T0+(n+off)*P
    if t.min()<tc<t.max():
     sel=np.abs(t-tc)<0.1
     if sel.sum(): print("   expected",("prim" if off==0 else "sec"),round(tc,2),"n",sel.sum(),"mean",round(float(y[sel].mean()),3),"min",round(float(y[sel].min()),3))
  allt.append(t);ally.append(y);alls+=[sec]*len(t)
 allt=np.concatenate(allt);ally=np.concatenate(ally)
 ph=((allt-T0)/P)%1
 nb=100;bi=np.minimum((ph*nb).astype(int),nb-1);cnt=np.bincount(bi,minlength=nb);prof=np.bincount(bi,weights=ally,minlength=nb)/np.maximum(cnt,1)
 print("fold min bin",int(np.argmin(prof)),"phase",round((np.argmin(prof)+.5)/nb,3),"depth",round(1-prof.min(),3),"count",cnt[np.argmin(prof)])
 print("phases bins prof near .0/.5:",np.round(prof[[0,1,99,49,50,51]],3),"cnt",cnt[[0,1,99,49,50,51]])
check("176615103",33.777925,1475.43)
check("430002604",17.408584,2843.36)
