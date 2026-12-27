import requests,time,pandas as pd
d=pd.read_csv('teams/deepseek2/cache/darkdisc/sieve_sigrel02.csv'); ids=[str(int(x)) for x in d.source_id]
for sid in ids[100:104]:
 t=time.time()
 try:
  r=requests.get(f'https://gea.esac.esa.int/data-server/data?ID=Gaia+DR4+{sid}&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV',timeout=30); print(sid,r.status_code,len(r.text),round(time.time()-t,1),r.text[:30])
 except Exception as e: print('err',round(time.time()-t,1),e)
