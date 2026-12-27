import numpy as np,pandas as pd,glob,os
from astropy.io import fits
for tic,P in [('238878215',0.35127664949341814),('76748236',0.4205)]:
    print('\n========',tic,'candidate P',P)
    files=sorted(glob.glob(f'teams/deepseek2/cache/leads/{tic}/*tess-spoc*.fits'))
    T=[];Y=[];S=[]
    for f in files:
        h=fits.open(f);d=h[1].data;q=np.asarray(d['QUALITY'],int);t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float)
        m=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[m];y=y[m]/np.median(y[m]);S.append(np.full(len(t),int(h[0].header['SECTOR'])));T.append(t);Y.append(y)
    T=np.concatenate(T);Y=np.concatenate(Y);S=np.concatenate(S)
    ph=((T-T[0])/P)%1
    print('P=',P,'profile:')
    for k in range(40):
        m=(ph>=k/40)&(ph<(k+1)/40); print(f'{k/40:.3f} {np.median(Y[m]):.4f}', end=' | ')
        if k%5==4: print()
    print('\nmin bin',np.nanmin([np.median(Y[(ph>=k/40)&(ph<(k+1)/40)]) for k in range(40)]))
    # separate primary/secondary: find phases of two minima in 40-bin profile
    prof=np.array([np.median(Y[(ph>=k/40)&(ph<(k+1)/40)]) for k in range(40)])
    print('lowest bins',np.argsort(prof)[:8],prof[np.argsort(prof)[:8]])
