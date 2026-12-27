import warnings, re, time, requests, pandas as pd
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
from astroquery.mast import Observations
out=Path('teams/deepseek2/cache/who_is_right/qlp'); out.mkdir(parents=True,exist_ok=True)
jobs=[]
for t in ['243337122','356014478']:
    for attempt in range(4):
        try:
            r=Observations.query_criteria(obs_collection='HLSP', target_name=t).to_pandas(); break
        except Exception as e: print('qerr',t,repr(e)[:80],flush=True); time.sleep(4)
    r=r[r.provenance_name=='QLP'].copy()
    print(t,'QLP',len(r),flush=True)
    for _,x in r.iterrows():
        m=re.search(r'[-_]s(\d{4})',x['obs_id']); sec=int(m.group(1)) if m else -1
        jobs.append((t,sec,x['obs_id'],x['dataURL']))
print('jobs',len(jobs),flush=True)
def get(job):
    tic,sec,oid,uri=job
    fn=uri.rsplit('/',1)[-1]
    d=out/f'tic_{tic}'; d.mkdir(parents=True,exist_ok=True); p=d/fn
    if p.exists() and p.stat().st_size>10000: return tic,sec,fn,p.stat().st_size,'skip'
    for a in range(4):
        try:
            r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':uri},timeout=120)
            if r.status_code==200 and len(r.content)>10000:
                p.write_bytes(r.content); return tic,sec,fn,len(r.content),'ok'
            print('bad',tic,sec,r.status_code,len(r.content),flush=True)
        except Exception as e: print('err',tic,sec,repr(e)[:80],flush=True)
        time.sleep(2)
    return tic,sec,fn,0,'FAIL'
with ThreadPoolExecutor(max_workers=3) as ex:
    for res in ex.map(get,jobs):
        if res[4]!='skip': print(res,flush=True)
pd.DataFrame(jobs,columns=['tic','sector','obs_id','dataURL']).to_csv(out.parent/'qlp_manifest.csv',index=False)
print('done',flush=True)
