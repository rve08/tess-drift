import sys,glob,os
import numpy as np,pandas as pd
from astropy.io import fits
sys.path.insert(0,'teams/claude/chat4/qlp_clock')
from qlp_time import true_time
print('qlp_time import ok')
for tic in ['249892331','143603179']:
    files=sorted(glob.glob(f'teams/deepseek2/cache/short/{tic}/*.fits'))
    print('\n====',tic,len(files))
    for f in files:
        h=fits.open(f);d=h[1].data;n=list(d.columns.names); t=np.asarray(d['TIME'],float); q=np.asarray(d['QUALITY'],int)
        ycol='PDCSAP_FLUX' if 'PDCSAP_FLUX' in n else ('SAP_FLUX' if 'SAP_FLUX' in n else 'DET_FLUX')
        y=np.asarray(d[ycol],float); m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m];y=y[m]; y=y/np.median(y)
        sec=int(h[0].header.get('SECTOR',0)); cad=np.median(np.diff(t))*86400
        # repair time if qlp bad sector
        if ('qlp' in os.path.basename(f)):
            # get ra dec from file header or TIC values
            pass
        print(os.path.basename(f)[:60], 'sec',sec,'cad',round(cad),'n',len(t),'t',round(t.min(),1),round(t.max(),1),'rms',round(np.std(y),4),'min',round(np.min(y),3),'col',ycol)
        # period search quick via phase dispersion around given lead
        P0=3.0 if tic=='249892331' else 2.9
        # rough scan 0.02 wide on 200s/120s only, use a few candidates
        if cad<400:
            tt=t-t.mean(); yy=y
            best=None
            for P in np.linspace(P0*0.95,P0*1.05,5000):
                ph=(tt/P)%1; nb=80; idx=np.minimum((ph*nb).astype(int),nb-1); cnt=np.bincount(idx,minlength=nb)
                mean=np.bincount(idx,yy,nb)/np.maximum(cnt,1); var=np.sum((yy-mean[idx])**2)
                if best is None or var<best[1]: best=(P,var)
            print('   best P in +-5%:',best[0])
