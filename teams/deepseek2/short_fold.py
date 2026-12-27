import numpy as np,pandas as pd,glob,os
from astropy.io import fits
for tic,P,fpat in [('249892331',3.016713, '*qlp*s0058*.fits'),('143603179',2.877753,'*s0067*0212-s_lc.fits'.replace('0212','0261'))]:
 f=glob.glob(f'teams/deepseek2/cache/short/{tic}/{fpat}')[0]
 h=fits.open(f);d=h[1].data;cols=list(d.columns.names); ycol='PDCSAP_FLUX' if 'PDCSAP_FLUX' in cols else 'SAP_FLUX'
 t=np.asarray(d['TIME'],float);y=np.asarray(d[ycol],float);q=np.asarray(d['QUALITY'],int)
 m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m]; y=y[m]; y=y/np.median(y)
 ph=((t/P)-0.3)%1  # arbitrary
 nbin=100; idx=np.minimum((ph*nbin).astype(int),nbin-1); prof=np.array([np.median(y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nbin)])
 print('\n===',tic,os.path.basename(f),'P',P,'min flux',np.nanmin(prof))
 # local minima
 for k in range(nbin):
  if np.isfinite(prof[k]) and prof[k]==np.nanmin(prof[max(0,k-2):min(nbin,k+3)]): print('  local min bin',k,'phase %.2f'%((k+.5)/nbin),'flux %.4f'%prof[k])
 # print selected profile
 print(' '.join('%.3f:%.3f'%(k/100,prof[k]) for k in range(0,100,5)))
