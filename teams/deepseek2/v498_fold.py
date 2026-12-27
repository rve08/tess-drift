import numpy as np, pandas as pd, glob
from astropy.io import fits
P_A=3.484806; T_A=1723.1091
P_B=1.438457; T_B=1727.4821
T=[];Y=[];S=[]
for f in sorted(glob.glob('teams/deepseek2/cache/v498/lc/*.fits')):
    h=fits.open(f); d=h[1].data; t=np.asarray(d['TIME'],float); y=np.asarray(d['PDCSAP_FLUX'],float); q=np.asarray(d['QUALITY'],int)
    m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m]; y=y[m]/np.median(y[m]); s=int(h[0].header['SECTOR']); T.append(t);Y.append(y);S.append(np.full(len(t),s))
T=np.concatenate(T);Y=np.concatenate(Y);S=np.concatenate(S)
for label,P,T0 in [('A',P_A,T_A),('B',P_B,T_B)]:
    ph=((T-T0)/P+0.5)%1-0.5
    print('=====',label,P,'binned profile by phase (50 bins) =====')
    for k in range(50):
        lo=-.5+k/50; hi=lo+1/50; m=(ph>=lo)&(ph<hi); 
        print(f'{lo+.01:.2f} {np.median(Y[m]):.4f} {m.sum()}', end=' | ')
        if k%5==4: print()
    # per-sector depth at phase 0 and 0.5
    for s in np.unique(S):
        ms=S==s; phs=ph[ms]; ys=Y[ms]
        print(s,'near0',np.nanpercentile(ys[np.abs(phs)<0.015],5),'near.5',np.nanpercentile(ys[np.abs(np.abs(phs)-.5)<0.015],5),'oot',np.nanmedian(ys[np.abs(phs)>.2]))
