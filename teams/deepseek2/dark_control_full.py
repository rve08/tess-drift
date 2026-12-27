import pandas as pd,numpy as np
d=pd.read_csv('teams/deepseek2/cache/darkdisc/dark_nss.csv'); row=d[d.source_id==5404908173836312448].iloc[0]
e=pd.read_csv('teams/deepseek2/cache/darkdisc/epoch_full_135917659.csv'); print(len(e),e.columns.tolist()[:12]); print(e[['g_obs_time','g_flux','g_mag']].head())
e=e[e.g_flux.notna()].copy(); med=np.median(e.g_flux); e['rel']=e.g_flux/med; e['phase']=((e.g_obs_time-row.t_periastron)/row.period)%1; f=e[e.rel<.8].sort_values('g_obs_time'); print('N',len(e),'faint<.8',len(f),'phase',f.phase.tolist(),'rel',f.rel.round(3).tolist()); print('span days', (f.phase.max()-f.phase.min())*row.period if len(f)>1 else None)
