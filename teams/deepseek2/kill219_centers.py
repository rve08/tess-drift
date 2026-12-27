import pathlib,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219'); T=[];Y=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);yy=y[m]/np.median(y[m]);Y.append(yy)
T=np.concatenate(T);Y=np.concatenate(Y)
for P in [2.7178520192,14.9622853485]:
 ph=(T/P)%1;nb=400;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 im=int(np.nanargmin(prof)); print('\nP',P,'deepest phase',(im+.5)/nb,prof[im]); # local minima list
 mins=[]
 for k in range(nb):
  if np.isfinite(prof[k]) and prof[k]<.995 and prof[k]<=prof[(k-1)%nb] and prof[k]<=prof[(k+1)%nb]: mins.append(((k+.5)/nb,prof[k]))
 print('mins',[(round(a,3),round(b,3)) for a,b in mins])
 print(' '.join('%.3f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,20)))
