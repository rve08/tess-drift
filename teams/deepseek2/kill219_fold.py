import pathlib,glob
import numpy as np,pandas as pd
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219'); secs=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[m];y=y[m];y=y/np.median(y);sec=int(h[0].header['SECTOR']);secs.append((sec,t,y)); print('sec',sec,'n',len(t),'cad',np.median(np.diff(t))*86400)
secs.sort(); T=np.concatenate([q[1] for q in secs]);Y=np.concatenate([q[2] for q in secs]);print('N',len(T))
for P in [2.7176,14.9655]:
 ph=(T/P)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 print('\nP',P,'min',np.nanmin(prof),'at',round((np.nanargmin(prof)+.5)/nb,3))
 print(' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,5)))
