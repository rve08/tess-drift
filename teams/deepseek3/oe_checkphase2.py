import sys, numpy as np
sys.path.insert(0,'.')
from oe_lib import load_dataset, fit_sector, P_FID, T0_FID
for ds in ["cut_r1.5","cut_r2.5","QLP","TARS"]:
    rec=load_dataset(ds,7)
    out,res=fit_sector(rec["t"],rec["flux"],rec["texp"])
    print(ds,"raw th6,7=",repr(res.x[6]),repr(res.x[7]),"tref",out["tmid"],"th6 mod P",res.x[6]%P_FID,"T0 mod P",T0_FID%P_FID)
    print("   phase of raw th6 vs T0:", ((res.x[6]-T0_FID)/P_FID)%1, " phase th7:",((res.x[7]-T0_FID)/P_FID)%1)
    # proper masked min
    from oe_lib import initial_centres
    print("   initial_centres Tp,Ts",initial_centres(rec["t"],rec["flux"]/np.median(rec["flux"]),P_FID)[:2])
