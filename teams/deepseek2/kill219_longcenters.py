import pathlib,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219');T=[];Y=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);Y.append(y[m]/np.median(y[m]))
T=np.concatenate(T);Y=np.concatenate(Y);P1=2.7178520192; ph=(T/P1)%1; keep=np.ones(len(T),bool)
for c in [.046,.536]: keep &= np.abs(((ph-c+.5)%1)-.5)>.08
for P in [14.976245,14.976]:
 ph=(T[keep]/P)%1;nb=400;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[keep][idx==k]) if (idx==k).sum()>3 else np.nan for k in range(nb)])
 # find deepest and second separated>0.15
 im=np.nanargmin(prof); cand=[k for k in range(nb) if abs(((k-im+nb/2)%nb)-nb/2)/nb>.15 and np.isfinite(prof[k])]; i2=min(cand,key=lambda k:prof[k]); print('P',P,'c1',round((im+.5)/nb,4),round(prof[im],3),'c2',round((i2+.5)/nb,4),round(prof[i2],3))
