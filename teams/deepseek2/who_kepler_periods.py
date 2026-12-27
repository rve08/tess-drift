import numpy as np, glob, time, pandas as pd
from astropy.io import fits
from pathlib import Path
out=Path('teams/deepseek2/cache/who_is_right')
# approximate periods from grok rows (latest published row)
P0s={9657096:2.138,4244929:0.341407,4078157:16.02554,8122124:0.249,7506164:0.558,8563964:0.338,8143170:28.78582}
ranges={9657096:0.004,4244929:0.0003,4078157:0.0002,8122124:0.003,7506164:0.002,8563964:0.002,8143170:0.004}
steps={9657096:1e-5,4244929:2e-6,4078157:5e-7,8122124:1.2e-6,7506164:4e-6,8563964:2e-6,8143170:1e-5}
res=[]
for k,P0 in P0s.items():
    t=[];f=[]
    for fn in sorted(glob.glob(f'teams/deepseek2/cache/who_is_right/kepler/kic_{k}/*.fits')):
        d=fits.open(fn)[1].data
        m=(d['SAP_QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
        tt=np.array(d['TIME'][m],float); ff=np.array(d['PDCSAP_FLUX'][m],float)
        # clip extreme outliers
        q=np.percentile(ff,[0.1,99.9]); mm=(ff>q[0]*0.7)&(ff<q[1]*1.3)
        t.append(tt[mm]); f.append(ff[mm]/np.median(ff[mm]))
    t=np.concatenate(t); f=np.concatenate(f)
    def stat(P,nb=400):
        ph=(t/P)%1.0
        idx=np.minimum((ph*nb).astype(int),nb-1)
        cnt=np.bincount(idx,minlength=nb); sm=np.bincount(idx,weights=f,minlength=nb)
        good=cnt>5
        mu=sm[good]/cnt[good]
        return np.std(mu)
    best=None
    for lev in range(2):
        grid=np.arange(P0-ranges[k],P0+ranges[k]+steps[k]/2,steps[k])
        val=np.array([stat(p) for p in grid])
        i=int(val.argmax()); best=(grid[i],val[i])
        print(k,'level',lev,'n',len(grid),'best',best[0],best[1],'time',time.strftime('%H:%M:%S'),flush=True)
        P0=best[0]; ranges[k]=steps[k]*2; steps[k]=steps[k]/12
    # local quadratic
    res.append(dict(kic=k,P_init=P0s[k],P_refined=best[0],stat=best[1],n_points=len(t),baseline=t.max()-t.min()))
    pd.DataFrame(res).to_csv(out/'kepler_periods.csv',index=False)
print(pd.DataFrame(res).to_string())
