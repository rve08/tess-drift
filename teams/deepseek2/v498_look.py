import numpy as np, pandas as pd, glob
from astropy.io import fits
P_A=3.484806; T_A=1723.1091
P_B=1.438457; T_B=1727.4821
files=sorted(glob.glob('teams/deepseek2/cache/v498/lc/*.fits'))
for f in files:
    h=fits.open(f); d=h[1].data; n=list(d.columns.names)
    t=np.asarray(d['TIME'],float); y=np.asarray(d['PDCSAP_FLUX'],float); q=np.asarray(d['QUALITY'],int)
    m=np.isfinite(t)&np.isfinite(y)&(q==0); t=t[m]; y=y[m]; y=y/np.median(y)
    print(f.split('\\')[-1], 'n',len(t),'dt',round(np.median(np.diff(t))*86400,1),'t',round(t.min(),2),round(t.max(),2),'rms',round(np.std(y),4),'min',round(y.min(),3),'cols',n[:12])
    for label,P,T in [('A',P_A,T_A),('B',P_B,T_B)]:
        ph=((t-T)/P+0.5)%1-0.5
        print('   ',label,'phase near0: min',round(np.percentile(y[np.abs(ph)<0.02],1),3),'phase near .5 count',np.sum(np.abs(np.abs(ph)-.5)<.02))
