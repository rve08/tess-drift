import pathlib,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219');T=[];Y=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);Y.append(y[m]/np.median(y[m]))
T=np.concatenate(T);Y=np.concatenate(Y);P1=2.7178520192; ph=(T/P1)%1; keep=np.ones(len(T),bool)
for c in [.046,.536]: keep &= np.abs(((ph-c+.5)%1)-.5)>.08
print('keep frac',keep.mean());
def stat(P):
 idx=np.minimum(((T[keep]/P)%1*200).astype(int),199);cnt=np.bincount(idx,minlength=200);mean=np.bincount(idx,Y[keep],200)/np.maximum(cnt,1);return np.sum((Y[keep]-mean[idx])**2)
for P0 in [14.9655,14.9622853]:
 print('P',P0,'stat',stat(P0)); ph=(T[keep]/P0)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[keep][idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)]);print('min',np.nanmin(prof),'at',round((np.nanargmin(prof)+.5)/nb,3)); print(' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,10)))
Ps=np.linspace(14.90,15.03,2001);vals=np.array([stat(P) for P in Ps]); print('best',Ps[np.argmin(vals)],vals.min())
