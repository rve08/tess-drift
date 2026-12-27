import pandas as pd,requests,pathlib,json
from astropy.io import fits
import numpy as np
d=pd.read_csv('teams/deepseek2/cache/kill933_products.csv'); d=d[d.provenance_name=='SPOC']; root=pathlib.Path('teams/deepseek2/cache/kill933');root.mkdir(exist_ok=True)
for _,r in d.iterrows():
 fn=r.dataURL.split('/')[-1];dest=root/fn
 if dest.exists(): continue
 rr=requests.get('https://mast.stsci.edu/api/v0.1/Download/file?uri='+requests.utils.quote(r.dataURL,safe=''),timeout=120); rr.raise_for_status();dest.write_bytes(rr.content);print('dl',fn,len(rr.content))
for f in sorted(root.glob('*.fits')):
 h=fits.open(f);dd=h[1].data;t=np.asarray(dd['TIME'],float);y=np.asarray(dd['PDCSAP_FLUX'],float);q=np.asarray(dd['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);print('sec',h[0].header['SECTOR'],'n',m.sum())
for P in [8.55618,5.28042]:
 T=[];Y=[]
 for f in sorted(root.glob('*.fits')):
  h=fits.open(f);dd=h[1].data;t=np.asarray(dd['TIME'],float);y=np.asarray(dd['PDCSAP_FLUX'],float);q=np.asarray(dd['QUALITY'],int);m=np.isfinite(t)&np.isfinite(y)&(q==0);T.append(t[m]);Y.append(y[m]/np.median(y[m]))
 T=np.concatenate(T);Y=np.concatenate(Y); ph=(T/P)%1;nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)]);print('P',P,'min',np.nanmin(prof),'at',round((np.nanargmin(prof)+.5)/nb,3)); print(' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,10)))
