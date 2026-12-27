import numpy as np,pandas as pd,glob
from astropy.io import fits
P=3.484806;T0=1723.1091; PB=1.438457; TB=1727.4821
def phase_center(t,P,T0,c): return ((t-(T0+c*P))/P+0.5)%1-0.5
secs=[]
for f in sorted(glob.glob('teams/deepseek2/cache/v498/lc/*.fits')):
    h=fits.open(f);d=h[1].data;t=np.asarray(d['TIME'],float);y=np.asarray(d['PDCSAP_FLUX'],float);q=np.asarray(d['QUALITY'],int)
    m=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[m];y=y[m]/np.median(y[m]);secs.append((int(h[0].header['SECTOR']),t,y))
grid=np.linspace(-0.14,0.14,15)
for typ,c in [('p',0),('s',.5)]:
    print('==== A',typ)
    for s,t,y in secs:
        u=phase_center(t,P,T0,c); m=np.abs(u)<.14
        ub=phase_center(t,PB,TB,0); us=phase_center(t,PB,TB,.5); good=(np.abs(ub)>.1)&(np.abs(us)>.1)
        mm=m&good; vals=[]
        for k in range(len(grid)-1):
            z=mm&(u>=grid[k])&(u<grid[k+1]); vals.append(np.median(y[z]) if z.sum()>3 else np.nan)
        print(s,' '.join('%.3f'%v for v in vals))
