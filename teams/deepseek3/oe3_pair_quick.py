import pandas as pd,numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
pairs={"441738417":0.676581,"170185718":1.328681,"387107961":2.714728,"176615103":33.777925,"187261476":1.178978,"430002604":17.408584,"431878376":1.348145}
dips={"441738417":[2785.96,3649.31],"170185718":[3508.62],"387107961":[4201.55,4202.39],"176615103":[1475.43],"187261476":[2917.72],"430002604":[2843.36],"431878376":[3691.96]}
for tic,P in pairs.items():
    files=sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz"))
    for f in files:
        z=np.load(f); t=z["t"]; fl=z["flux"]; q=z["quality"].astype(int); good=(q==0)&np.isfinite(fl); t=t[good]; fl=fl[good]; y=fl/np.nanmedian(fl)
        ph=(t/P)%1; nb=100; bi=np.minimum((ph*nb).astype(int),nb-1); cnt=np.bincount(bi,minlength=nb); prof=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1)
        k=np.argmin(np.where(cnt>2,prof,9)); pmin=(k+.5)/nb
        print("\n",tic,f.name,"sector",f.stem.split("_s")[1].split("_")[0],"P",P,"minphase",round(pmin,3),"depth",round(1-prof[k],4))
        for td in dips[tic]:
            if t.min()-0.1<=td<=t.max()+0.1:
                pd_=(td/P)%1; dd=abs(((pd_-pmin+.5)%1)-.5)
                print("   dip",td,"phase",round(pd_,3),"dist_to_min",round(dd,3),"phase_units_days",round(dd*P,3))
                # also find profile value at dip phase
                kk=min(int(pd_*nb),nb-1); print("    prof at dip bin",round(prof[kk],4),"depth vs med",round(1-prof[kk]/np.median(prof),4))
