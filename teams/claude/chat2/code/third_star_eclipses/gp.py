"""Gaia DR4 single-visit brightness of the special stars"""
import requests,time,json,sys,os,re
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('plan.json'));U={u['tic']:u for k in 'FNE' for u in P[k]}
def one(t):
    s=U[t]['id'];f=f'gp/{t}.csv'
    if os.path.exists(f): return t,'have'
    for k in range(3):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=s,RELEASE='Gaia DR4',FORMAT='csv',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY'),timeout=200)
            if r.ok and len(r.content)>1000: open(f,'wb').write(r.content);return t,len(r.content)
            e=f'{r.status_code} {len(r.content)}'
        except Exception as x: e=str(x)[:80]
        time.sleep(10)
    return t,e
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,sys.argv[1:]): print(*x,flush=True)
