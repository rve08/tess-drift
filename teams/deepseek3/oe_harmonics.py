import numpy as np, pandas as pd, sys
sys.path.insert(0,'.')
from oe_lib import load_dataset, fit_sector, model, P_FID
for ds in ["cut_r1.5","cut_r2.5","QLP","TARS"]:
  for sec in ([7,34,88,111] if ds.startswith("cut") else [7,34,88]):
    rec=load_dataset(ds,sec); t=rec["t"]; y=rec["flux"]/np.median(rec["flux"])
    out,res=fit_sector(t,y,rec["texp"]); th=res.x
    r=y-model(th,t,rec["texp"],out["tmid"])
    ph=((t-th[6])/P_FID)%1
    OOT=(np.minimum(ph,1-ph)>.06)&(np.abs(ph-.5)>.06)
    X=np.column_stack([np.ones(OOT.sum()),np.cos(2*np.pi*ph[OOT]),np.sin(2*np.pi*ph[OOT]),np.cos(4*np.pi*ph[OOT]),np.sin(4*np.pi*ph[OOT])])
    b=np.linalg.lstsq(X,r[OOT],rcond=None)[0]
    amp1=np.hypot(b[1],b[2]); ph1=np.arctan2(b[2],b[1]); amp2=np.hypot(b[3],b[4]); ph2=np.arctan2(b[4],b[3])
    print(f"{ds:8s} S{sec:3d} OOTn={OOT.sum()} amp1={amp1:.4f} ph1={ph1:+.2f} amp2={amp2:.4f} ph2={ph2:+.2f} rmsOOT={r[OOT].std():.4f}")
