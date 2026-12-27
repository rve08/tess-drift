import pandas as pd,numpy as np
for tic,P,T0 in [('238878215',0.351281501,0.10293),('76748236',0.420468028,0.25464)]:
    d=pd.read_csv(f'teams/deepseek2/cache/leads/asassn_{tic}.csv',comment='#')
    d['t']=d.bjd-2457000
    print('\n=====',tic,'P',P,'T0',T0)
    z=d[(d.band=='g')&(d.detected==1)&d.mag.notna()].copy(); z['yr']=np.floor(z.t/365.25).astype(int)
    for yr,g in z.groupby('yr'):
        if len(g)<80: continue
        ph=((g.t-T0)/P)%1
        nbin=25; idx=np.minimum((ph*nbin).astype(int),nbin-1); prof=np.array([np.median(g.mag[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nbin)])
        k0=np.nanargmax(prof); med=np.nanmedian(g.mag)
        print('yr',yr,'n',len(g),'faintest phase %.2f depth %.3f mag'%((k0+.5)/nbin,prof[k0]-med))
