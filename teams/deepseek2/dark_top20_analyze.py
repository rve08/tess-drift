import glob,os,numpy as np,pandas as pd
d=pd.read_csv('teams/deepseek2/cache/darkdisc/dark_nss.csv'); d=d.set_index('source_id')
for f in glob.glob('teams/deepseek2/cache/darkdisc/epoch2/*.csv'):
 sid=int(os.path.basename(f).split('.')[0]);
 try: e=pd.read_csv(f); row=d.loc[sid]
 except Exception as ex: print(sid,'err',ex); continue
 e=e[e.g_flux.notna()].copy();
 if len(e)==0: print(sid,'no good'); continue
 rel=e.g_flux/np.median(e.g_flux); ph=((e.g_obs_time-row.t_periastron)/row.period)%1
 # robust sigma and deep points
 med=np.median(rel); sig=1.4826*np.median(np.abs(rel-med)); thr=.9
 m=rel<thr; n=m.sum(); fph=np.sort(ph[m]);
 span=0; 
 if n>=2:
  # largest gap -> wrap arc containing all? for n points incl outlier? use smallest arc containing 80%? print span of main cluster via largest gap among faint points if n>1
  gaps=np.diff(np.r_[fph,fph[0]+1]); span=1-gaps.max()
 print(sid,'N',len(e),'sigrel',round(row.phot_g_mean_flux_error*np.sqrt(row.phot_g_n_obs)/row.phot_g_mean_flux,3),'P',round(row.period,1),'faint<.9',n,'span%',round(span*100,2),'phases',np.round(fph,3).tolist())
