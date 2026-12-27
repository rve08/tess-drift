import numpy as np, pandas as pd, glob
from astropy.io import fits
P=1.7870458807155059
TP=-0.4486327906065082-1802.5
T0=TP-0.001871320427631884
files=sorted(glob.glob('teams/deepseek2/cache/lc/*tess-spoc*.fits'))
rows=[]
for f in files:
    h=fits.open(f); d=h[1].data; t=np.asarray(d['TIME'],float); y=np.asarray(d['PDCSAP_FLUX'],float); q=np.asarray(d['QUALITY'],int)
    m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m]; y=y[m]/np.nanmedian(y[m])
    ph=((t-T0)/P+0.5)%1-0.5
    sec=((t-T0)/P)%1
    for typ,w0 in [('p',0.0),('s',0.5)]:
        # circular distance to approximate center
        center=0.1567 if typ=='p' else 0.6567
        dist=np.abs(((sec-center+0.5)%1)-0.5)
        win=dist<0.065
        oot=(dist>0.10)&(dist<0.20)
        base=np.median(y[oot]) if oot.sum()>10 else 1.0
        dep=base-y[win]
        w=np.clip(dep,0,None)
        c=center+np.sum((dist[win]**2*np.sign(((sec[win]-center+0.5)%1)-0.5))*w)/max(w.sum(),1e-9)  # not right sign handling
        # simpler: circular mean using offsets
        off=((sec[win]-center+0.5)%1)-0.5
        c=center+np.sum(off*w)/max(w.sum(),1e-9)
        rows.append(dict(sector=int(h[0].header['SECTOR']),type=typ,center=c,base=base,rms=np.std(y[oot]),n=win.sum(),depth=base-np.percentile(y[win],5)))
print(pd.DataFrame(rows).to_string(index=False))
