import pathlib,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219');T=[];Y=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);Y.append(y[m]/np.median(y[m]))
T=np.concatenate(T);Y=np.concatenate(Y);P1=2.7178520192; ph=(T/P1)%1; keep=np.ones(len(T),bool)
for c in [.046,.536]: keep &= np.abs(((ph-c+.5)%1)-.5)>.08
for P in [14.976245,14.9760]:
 ph=(T[keep]/P)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[keep][idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)]);print('\nP',P,'min',np.nanmin(prof),'at',round((np.nanargmin(prof)+.5)/nb,3)); print(' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,10)))
