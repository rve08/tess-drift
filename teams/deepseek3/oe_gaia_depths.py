import numpy as np, pandas as pd, sys
sys.path.insert(0,'.')
from oe_lib import profile_avg
d=pd.read_csv("cache/odd_eclipses/gaia/EPOCH_PHOTOMETRY.csv")
P,T0=3.1632004,1494.18614
d["btjd"]=d.g_obs_time-1802.5
d["ph"]=((d.btjd-T0)/P)%1
d0=np.minimum(d.ph,1-d.ph); ds=np.abs(d.ph-.5); d["oot"]=(d0>.035)&(ds>.035)
d["gp"]=profile_avg(d.btjd.values,T0,P,0.001,0.0359,2.1)
d["gs"]=profile_avg(d.btjd.values,T0+0.5*P,P,0.001,0.0363,3.0)
for i,row in d.sort_values("btjd").iterrows():
    if row.gp>.05 or row.gs>.05:
        # nearby OOT baseline
        inds=d.index[(abs(d.btjd-row.btjd)<2.0)&d.oot]
        B=d.loc[inds,"g_flux"].median() if len(inds) else np.nan
        typ="P" if row.gp>row.gs else "S"; g=row.gp if typ=="P" else row.gs
        D=(1-row.g_flux/B)/g if np.isfinite(B) else np.nan
        print(i, "btjd %.2f"%row.btjd,"ph %.4f"%row.ph,"g_profile %.3f"%g, "B %.0f"%B if np.isfinite(B) else "B nan","flux %.0f"%row.g_flux,"D=%.3f"%D if np.isfinite(D) else "D nan", "n_obs",row.g_n_obs)
# special 1769.399 joint with 1769.325
a=d[d.btjd.sub(1769.3989).abs()<1e-3].iloc[0]; b=d[d.btjd.sub(1769.3249).abs()<1e-3].iloc[0]
f1,f0=a.g_flux,b.g_flux; g1,g0=a.gp,b.gp
D=(1-f1/f0)/(g1-g0*f1/f0); B=f1/(1-D*g1)
print("1769 joint: D=%.3f B=%.0f (g1=%.3f g0=%.3f)"%(D,B,g1,g0))
# also all near-event for secondary details
for i,row in d[(d.gs>.01)].sort_values("btjd").iterrows():
    inds=d.index[(abs(d.btjd-row.btjd)<2.0)&d.oot]
    B=d.loc[inds,"g_flux"].median() if len(inds) else np.nan
    print("near secondary",i,row.btjd,row.g_flux,"gs",round(row.gs,3),"B",B,"D", (1-row.g_flux/(B*row.gs)) if np.isfinite(B) and row.gs>0 else np.nan,"nobs",row.g_n_obs)
# BP/RP depths for 1361.348 and 171.938/1769
for tt in [171.9383,1361.3480,1769.3989]:
    r=d[d.btjd.sub(tt).abs()<1e-3].iloc[0]
    inds=d.index[(abs(d.btjd-r.btjd)<2.0)&d.oot]
    Bg=d.loc[inds,"g_flux"].median(); Bbp=d.loc[inds,"bp_flux"].median(); Brp=d.loc[inds,"rp_flux"].median()
    print("primary",round(tt,2),"G D",round(1-r.g_flux/(Bg*r.gp),3),"BP D",round(1-r.bp_flux/(Bbp*r.gp),3) if np.isfinite(r.bp_flux) else None,"RP D",round(1-r.rp_flux/(Brp*r.gp),3) if np.isfinite(r.rp_flux) else None,"n_oot",len(inds),"nobs",r.g_n_obs)
