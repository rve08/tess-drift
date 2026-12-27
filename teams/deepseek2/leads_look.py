import numpy as np, pandas as pd, glob, os
from astropy.io import fits
for tic,P in [('238878215',0.35127664949341814),('76748236',0.4205)]:
    print('\n========',tic,'candidate P',P)
    files=sorted(glob.glob(f'teams/deepseek2/cache/leads/{tic}/*.fits'))
    for f in files:
        h=fits.open(f); d=h[1].data; n=list(d.columns.names); t=np.asarray(d['TIME'],float); q=np.asarray(d['QUALITY'],int)
        ycol='PDCSAP_FLUX' if 'PDCSAP_FLUX' in n else ('SAP_FLUX' if 'SAP_FLUX' in n else 'DET_FLUX')
        y=np.asarray(d[ycol],float); m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m]; y=y[m]; y=y/np.median(y)
        cad=np.median(np.diff(t))*86400
        ph=((t-t[0])/P)%1
        print(os.path.basename(f)[:55], 'n',len(t),'cad',round(cad),'t',round(t.min(),1),round(t.max(),1),'rms',round(np.std(y),4),'min',round(y.min(),3),'col',ycol)
