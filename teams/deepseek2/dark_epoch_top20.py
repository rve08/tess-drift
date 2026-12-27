import numpy as np,pandas as pd,requests,pathlib,concurrent.futures as cf,time
D=pd.read_csv('teams/deepseek2/cache/darkdisc/sieve_sigrel02.csv'); D['sig_rel']=D.phot_g_mean_flux_error*np.sqrt(D.phot_g_n_obs)/D.phot_g_mean_flux
ex=['DSCT','SXPHE','SPB','CEP','BCEP','RR','RCB','LPV','ELL','ACV','BE','GCAS','WD','SDB','YSO']
D=D[~D.phot_variable_best_class.fillna('').apply(lambda x:any(e in x for e in ex))].sort_values('sig_rel',ascending=False).head(20)
out=pathlib.Path('teams/deepseek2/cache/darkdisc/epoch2');out.mkdir(exist_ok=True)
def get(sid):
 f=out/f'{sid}.csv'
 if f.exists() and f.stat().st_size>200: return sid,'skip'
 u=f'https://gea.esac.esa.int/data-server/data?ID=Gaia+DR4+{sid}&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV'
 try:
  r=requests.get(u,timeout=70)
  if r.status_code==200 and r.text.startswith('solution_id'): f.write_text(r.text); return sid,len(r.text)
 except Exception as e: return sid,'fail'
 return sid,'fail'
t=time.time()
with cf.ThreadPoolExecutor(max_workers=4) as ex2:
 for res in ex2.map(get,[str(int(x)) for x in D.source_id]): print(res,round(time.time()-t,1),flush=True)

