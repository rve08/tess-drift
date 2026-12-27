import numpy as np,pandas as pd,glob
from astropy.io import fits
for tic,P in [('238878215',0.351277941),('76748236',0.420466363)]:
    files=sorted(glob.glob(f'teams/deepseek2/cache/leads/{tic}/*tess-spoc*.fits'))
    T=[];Y=[];S=[]
    for f in files:
        h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int)
        m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m];y=y[m]/np.median(y[m]);T.append(t);Y.append(y);S.append(np.full(len(t),int(h[0].header['SECTOR'])))
    T=np.concatenate(T);Y=np.concatenate(Y);S=np.concatenate(S)
    ph=(T/P)%1
    print('\n',tic,'P',P,'phase min positions with T0=0:')
    nbin=200; idx=np.minimum((ph*nbin).astype(int),nbin-1); prof=np.array([np.median(Y[idx==k]) for k in range(nbin)])
    for k in np.argsort(prof)[:10]: print('  %.4f %.4f'%((k+.5)/nbin,prof[k]))
