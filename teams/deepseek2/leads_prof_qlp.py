import numpy as np,pandas as pd,glob,os
from astropy.io import fits
for tic,P in [('238878215',0.35127664949341814),('76748236',0.4205)]:
    print('\n========',tic)
    files=sorted(glob.glob(f'teams/deepseek2/cache/leads/{tic}/*.fits'))
    for f in files:
        if 'tess-spoc' in f: continue  # use QLP for all sectors to compare; print QLP only
        h=fits.open(f); d=h[1].data; cols=list(d.columns.names)
        ycol='SAP_FLUX' if 'SAP_FLUX' in cols else 'PDCSAP_FLUX'
        t=np.asarray(d['TIME'],float); y=np.asarray(d[ycol],float); q=np.asarray(d['QUALITY'],int)
        m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m];y=y[m];y=y/np.median(y);
        sec=int(h[0].header.get('SECTOR',0)); cad=np.median(np.diff(t))*86400
        ph=((t-t[0])/P)%1
        # 100-bin median profile
        nbin=100; idx=np.minimum((ph*nbin).astype(int),nbin-1)
        prof=np.array([np.median(y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nbin)])
        # find min bin & opposite minimum
        k0=np.nanargmin(prof); k1=(k0+50)%100
        # local refine near k1 +-10
        ks=[(k1+d)%100 for d in range(-10,11)]; k1b=ks[np.nanargmin(prof[ks])]
        print('QLP sec',sec,'cad',round(cad),'n',len(t),'min1 phase %.3f val %.4f; min2 %.3f val %.4f; diff=%.3f'%((k0+.5)/nbin,prof[k0],(k1b+.5)/nbin,prof[k1b],((k1b-k0)%100)/100))

