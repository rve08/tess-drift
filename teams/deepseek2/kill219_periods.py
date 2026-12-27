import pathlib,glob,numpy as np
from astropy.io import fits
root=pathlib.Path('teams/deepseek2/cache/kill219'); secs=[]
for f in sorted(root.glob('*tess-spoc*.fits')):
 h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[m];y=y[m];y=y/np.median(y);secs.append((int(h[0].header['SECTOR']),t,y))
secs.sort(); T=np.concatenate([q[1] for q in secs]);Y=np.concatenate([q[2] for q in secs])
for P0 in [2.7176,14.9655]:
 def stat(P):
  idx=np.minimum(((T/P)%1*200).astype(int),199);cnt=np.bincount(idx,minlength=200);mean=np.bincount(idx,Y,200)/np.maximum(cnt,1);return np.sum((Y-mean[idx])**2)
 Ps=np.linspace(P0*.9995,P0*1.0005,1001); vals=np.array([stat(P) for P in Ps]);i=np.argmin(vals);print(P0,'->',Ps[i],'stat',vals[i],'at0',stat(P0));
 # fine
 Ps2=np.linspace(Ps[i]-.0002,Ps[i]+.0002,401);vals2=np.array([stat(P) for P in Ps2]);print('fine',Ps2[np.argmin(vals2)],vals2.min())
