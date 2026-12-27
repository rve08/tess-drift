import pandas as pd, numpy as np, sys
sys.path.insert(0,'.')
r=pd.read_csv("cache/odd_eclipses/fit_results.csv")
print(r[["dataset","sector","tmid","T_p","T_s","phase_sep"]].to_string())
from oe_lib import load_dataset, P_FID, T0_FID
for ds in ["cut_r1.5","QLP","TARS"]:
    rec=load_dataset(ds,7); t=rec["t"]; y=rec["flux"]; y=y/np.median(y)
    ph=((t-T0_FID)/P_FID)%1
    # find phase of min in bins
    nb=1000; bi=(ph*nb).astype(int); m=np.bincount(bi,weights=y,minlength=nb)/np.maximum(np.bincount(bi,minlength=nb),1)
    k=np.argmin(m); print(ds,"S7 min phase-bin",(k+.5)/nb,"value",m[k],"time near",T0_FID+((k+.5)/nb)*P_FID)
    # residual phase of our fit T_p
    for c in ["T_p","T_s"]: print("   ours",c,"phase",((r[(r.dataset==ds)&(r.sector==7)][c].values[0]-T0_FID)/P_FID)%1)
