import requests,sys,time,json
P=json.load(open('plan.json'));U={u['tic']:u for k in 'FNE' for u in P[k]}
from concurrent.futures import ThreadPoolExecutor
def one(a):
    t,ty=a
    for k in range(2):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=U[t]['id'],RELEASE='Gaia DR4',FORMAT='csv',RETRIEVAL_TYPE=ty),timeout=200)
            if r.ok and len(r.content)>400: open(f'rvs/{t}_{ty}.csv','wb').write(r.content);return t,ty,len(r.content)
            e=f'{r.status_code} {len(r.content)}'
        except Exception as x: e=str(x)[:80]
        time.sleep(6)
    return t,ty,'FAILED',e
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,[(t,ty) for t in sys.argv[1:] for ty in('EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_PARAMETERS_RVS_DOUBLE')]): print(*x,flush=True)
