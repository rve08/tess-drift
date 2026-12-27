import pandas as pd, numpy as np, sys
sys.path.insert(0,'.')
from oe_lib import profile_avg
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv"); P,T0=3.1632004,1494.18614
d["btjd"]=d.g_obs_time-1802.5; ph=((d.btjd-T0)/P)%1; d0=np.minimum(ph,1-ph); ds=np.abs(ph-.5); d["oot"]=(d0>.035)&(ds>.035)
for tt in [171.9383,1361.3480]:
    r=d[d.btjd.sub(tt).abs()<1e-3].iloc[0]; inds=d.index[(abs(d.btjd-r.btjd)<2.0)&d.oot]
    gp=profile_avg(np.array([r.btjd]),T0,P,0.001,0.0359,2.1)[0]
    for band,fc in [("G","g_flux"),("BP","bp_flux"),("RP","rp_flux")]:
        B=d.loc[inds,fc].median(); D=(1-r[fc]/B)/gp if np.isfinite(r[fc]) else np.nan
        print(round(tt,1),band,"B",round(B),"flux",r[fc],"profile",round(gp,3),"depth",round(D,3))
