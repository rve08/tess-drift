import pathlib,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219');T=[];Y=[];S=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);Y.append(y[m]/np.median(y[m]));S.append(np.full(m.sum(),int(h[0].header['SECTOR'])))
T=np.concatenate(T);Y=np.concatenate(Y);S=np.concatenate(S);P1=2.7178520192; ph=(T/P1)%1; keep=np.ones(len(T),bool)
for c in [.046,.536]: keep &= np.abs(((ph-c+.5)%1)-.5)>.08
P=14.9655; ph=(T[keep]/P)%1; nb=1000; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[keep][idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
mins=[(k,prof[k]) for k in range(nb) if np.isfinite(prof[k]) and prof[k]<.995 and prof[k]<=prof[(k-1)%nb] and prof[k]<=prof[(k+1)%nb]]; print([(round((k+.5)/nb,4),round(v,3)) for k,v in mins][:30])
# coarse around potential secondary .3-.45
print('around .25-.50:', [(round((k+.5)/nb,3),round(prof[k],4)) for k in range(250,500,20)])
print('primary:',[(round((k+.5)/nb,3),round(prof[k],4)) for k in range(850,930,5)])
