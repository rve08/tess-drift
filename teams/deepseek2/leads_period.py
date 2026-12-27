import numpy as np,pandas as pd,glob,os
from astropy.io import fits
rng={}
# choose file, candidate period
jobs=[('238878215','*tess-spoc*s0067*.fits',0.35127664949341814),('76748236','*qlp*s0062*.fits',0.4205)]
for tic,pat,P0 in jobs:
    f=glob.glob(f'teams/deepseek2/cache/leads/{tic}/{pat}')[0]
    h=fits.open(f);d=h[1].data;cols=list(d.columns.names); ycol='PDCSAP_FLUX' if 'PDCSAP_FLUX' in cols else 'SAP_FLUX'
    t=np.asarray(d['TIME'],float);y=np.asarray(d[ycol],float);q=np.asarray(d['QUALITY'],int)
    m=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[m];y=y[m];y=y/np.median(y);t=t-t.mean()
    print(tic,'using',os.path.basename(f),len(t),'cand',P0)
    def stat(freq,nbin=80):
        idx=((t*freq)%1*nbin).astype(int); idx=np.minimum(idx,nbin-1)
        s=np.bincount(idx,y,nbin); n=np.bincount(idx,None,nbin)
        with np.errstate(divide='ignore',invalid='ignore'):
            mean=s/n; var=np.bincount(idx,(y-mean[idx])**2,nbin)
        return np.nansum(var)
    f0=1/P0
    grid=np.linspace(f0*0.98,f0*1.02,4001)
    S=np.array([stat(f) for f in grid]); i=np.argmin(S); fbest=grid[i]
    # refine
    grid=np.linspace(fbest-0.0001,fbest+0.0001,401); S=np.array([stat(f,200) for f in grid]); i=np.argmin(S); fbest=grid[i]
    print('P best %.9f d, f %.8f, stat %.4g vs candidate %.4g'%(1/fbest,fbest,S[i],stat(f0,200)))
