import numpy as np, pandas as pd, pathlib
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str})
teb=pd.read_csv("cache/odd_eclipses/tesseb_matches_parsed.csv",dtype={"tic":str})
for tic in ["285339013","468997317"]:
    P=float(teb[teb.tic==tic].P_pair.iloc[0]); t0=float(teb[teb.tic==tic].t0.iloc[0]); print("==",tic,P,t0)
    for f in sorted(pathlib.Path("cache/odd_eclipses/scanangle/tess").glob(f"{tic}_*.npz")):
        z=np.load(f); t=z["t"].astype(float); f0=z["f"].astype(float); y=f0/np.nanmedian(f0)-1
        ph=((t-t0)/P)%1
        nb=200; bi=(ph*nb).astype(int); cnt=np.bincount(bi,minlength=nb); mean=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1)
        k=np.argmin(np.where(cnt>3,mean,9)); print(f.stem, "minphase",round((k+.5)/nb,4),"depth",round(-mean[k],4), "n",len(t))
