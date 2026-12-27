import numpy as np,pandas as pd,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
for tic,P0,span,dip in [("176615103",33.777925,0.08,1475.43),("430002604",17.408584,0.04,2843.36)]:
    ts=[];ys=[];secs=[]
    for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
        z=np.load(f); t=z["t"];fl=z["flux"];q=z["quality"].astype(int); good=(q==0)&np.isfinite(fl); t=t[good]; y=fl[good]/np.nanmedian(fl[good]); ts.append(t);ys.append(y);secs+= [int(f.stem.split("_s")[1].split("_")[0])]*len(t)
    t=np.concatenate(ts);y=np.concatenate(ys);secs=np.array(secs)
    # only around y<1.3 removes weird bright outlier; simple clip to 0.5-1.5
    k=(y>0.5)&(y<1.5); t,y,secs=t[k],y[k],secs[k]
    print("\n==",tic,"N",len(t),"secs",np.unique(secs),"span",t.min(),t.max())
    best=None
    for P in np.arange(P0-span,P0+span+1e-9,span/200):
        ph=(t/P)%1; nb=100; bi=np.minimum((ph*nb).astype(int),nb-1); cnt=np.bincount(bi,minlength=nb); prof=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1)
        # score deepest deficit relative to median (only bins with cnt>5)
        sc=1-np.nanmin(np.where(cnt>5,prof,np.nan))
        if best is None or sc>best[0]: best=(sc,P,prof,cnt)
    sc,P,prof,cnt=best
    print("best P",P,"deepest depth",round(sc,4),"dip phase relative best",round((dip/P)%1,4))
    # phase at dip and best bin
    nb=100; k=np.nanargmin(np.where(cnt>5,prof,np.nan)); print(" min bin phase",round((k+.5)/nb,4),"depth",round(1-prof[k],4),"count",cnt[k])
    phd=(dip/P)%1; kd=min(int(phd*nb),nb-1); print(" dip phase",round(phd,4),"profile at dip bin",round(prof[kd],4),"cnt",cnt[kd])
    # print profile near min e.g. +-5 bins
    print(" prof near min",np.round(prof[[(k+j)%nb for j in range(-3,4)]],3))
