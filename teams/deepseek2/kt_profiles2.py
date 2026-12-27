import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_tess
from kt_tess_model import initial_centres
for tic,P0 in [("349202681",9.04),("453535118",3.48)]:
    print("\n############",tic)
    recs=load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False)
    for r in sorted(recs,key=lambda z:(z["prov"],z["sector"])):
        if tic=="349202681" and r["prov"]!="QLP": continue
        t,y=r["t"],r["y"]
        Tp,Ts,dp0,ds0=initial_centres(t,y,P0)
        for tag,T in [("P",Tp),("S",Ts)]:
            x=(((t-T+P0/2)%P0)-P0/2)*24
            m=np.abs(x)<6.0
            edges=np.linspace(-6,6,49)
            idx=np.digitize(x[m],edges)-1
            prof=[]
            for j in range(48):
                q=idx==j
                prof.append((1-np.mean(y[m][q]))*100 if q.sum()>0 else np.nan)
            s=" ".join("  .  " if not np.isfinite(v) else "%5.2f"%v for v in prof)
            base=np.median(y[np.abs(x)>8])
            print("%-9s S%-3d %s T0=%.3f |%s|"%(r["prov"],r["sector"],tag,T,s))
