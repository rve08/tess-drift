import pandas as pd,numpy as np
for tic,P,T0 in [('238878215',0.351281501,0.10293),('76748236',0.420468028,0.25464)]:
    d=pd.read_csv(f'teams/deepseek2/cache/leads/asassn_{tic}.csv',comment='#')
    d['t']=d.bjd-2457000
    print('\n=====',tic,'P',P)
    for band in ['g','V']:
        z=d[(d.band==band)&(d.detected==1)&d.mag.notna()].copy()
        if len(z)==0: continue
        z['yr']=np.floor((z.t)/365.25).astype(int)
        print(' band',band,'N',len(z))
        for yr,g in z.groupby('yr'):
            if len(g)<30: continue
            ph=((g.t-T0)/P)%1
            nbin=20; idx=np.minimum((ph*nbin).astype(int),nbin-1); prof=np.array([np.median(g.mag[idx==k]) for k in range(nbin)])
            k0=np.argmin(prof); mn=prof[k0]; med=np.median(g.mag)
            print('  yr',yr,'n',len(g),'t',round(g.t.min()),round(g.t.max()),'minphase %.3f depth %.3f mag (%.3f)'%((k0+.5)/nbin, mn-med, med))

