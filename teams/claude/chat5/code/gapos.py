# Gaia DR4 per-visit positions (EPOCH_ASTROMETRY), at most 2 requests at a time
import requests,sys,time,os
from concurrent.futures import ThreadPoolExecutor
def get(sid):
    f=f'/root/work/astro/{sid}.csv'
    if os.path.exists(f) and os.path.getsize(f)>5000:return
    for k in range(5):
        t=time.time()
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_ASTROMETRY',FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=280)
            if r.ok and r.content[:11]==b'solution_id':open(f,'wb').write(r.content);print(sid,len(r.content),round(time.time()-t),'s',flush=True);return
            e=f'{r.status_code} {len(r.content)} {r.content[:80]}'
        except Exception as x:e=str(x)[:90]
        print(sid,'retry',e,flush=True);time.sleep(8+8*k)
    print('FAILED',sid,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as p:list(p.map(get,sys.argv[1:]))
    print('DONE')
