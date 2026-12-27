import pandas as pd, numpy as np, os
TEAM=os.path.dirname(os.path.abspath(__file__))
R=pd.read_csv(os.path.join(TEAM,'gaia_sweep_results.csv'))
S=pd.read_csv(os.path.join(TEAM,'..','claude','code','dark_disc_sweep','sample.csv'))
ids=[5593826360487373696,4072838768640644480,5855973129695164160,5867571293757941632,1992612216849040640,4144848499567925120,3051609624280753664,5404908173836312448,427087807010098048]
cols=['source_id','part','cls','n_epochs','mad','sn','P','T','L','frac','D','cov','hit','miss','R','lim','ratio','dbp','drp','color_ok']
print(R[R.source_id.isin(ids)][cols].round(3).to_string(index=False))
for sid in ids:
    r=R[R.source_id==sid].iloc[0]
    path=os.path.join(TEAM,'cache','darkdisc','gaia_sweep','raw','%d.csv'%sid)
    d=pd.read_csv(path); t=d.g_obs_time.values-1802.5; f=d.g_flux.values/np.nanmedian(d.g_flux.values)
    P=r['P']; T=r['T']; ph=((t-T)/P)%1
    bins=np.arange(0,1.0001,0.1); med=[]; nn=[]
    for a,b in zip(bins[:-1],bins[1:]):
        k=(ph>=a)&(ph<b); nn.append(int(k.sum())); med.append(np.median(f[k]) if k.sum() else np.nan)
    print('\n',sid,'cls',S.loc[S.source_id==sid,'cls'].iloc[0],'P_fit %.1f'%P,'D %.3f'%r['D'],'n',len(f))
    print(' 10 phase-bin n:',nn)
    print(' 10 phase-bin med f:',np.round(med,3))
    print(' min/max/percentiles f:',np.round(np.percentile(f,[0,5,25,50,75,95,100]),3))
