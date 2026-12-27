import csv,os,time,requests,sys,concurrent.futures as cf
import json
O=json.load(open('/home/claude/rv/pl/stars.json'));os.makedirs('/home/claude/rv/pl/ep',exist_ok=True);J=[(o['gaia']['source_id'],k) for o in O.values() for k in('EPOCH_ASTROMETRY','EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_PARAMETERS_RVS_DOUBLE')]+[(c['source_id'],'EPOCH_ASTROMETRY') for o in O.values() for c in o['ctl']]
def dl(a):
    g,k=a;f=f'/home/claude/rv/pl/ep/{g}_{k}.csv';e=''
    if os.path.exists(f) and os.path.getsize(f)>500: return g,k,'have'
    for i in range(5):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=g,RELEASE='Gaia DR4',RETRIEVAL_TYPE=k,FORMAT='csv'),timeout=200)
            if r.ok and r.content[:11]==b'solution_id': open(f,'wb').write(r.content);return g,k,len(r.content)
            e=str(r.status_code)+' '+r.text[:60].replace('\n',' ')
            if r.status_code in(204,400,404) or (r.ok and len(r.content)<300): return g,k,'none '+e
        except Exception as x: e=repr(x)[:60]
        time.sleep(4+4*i)
    return g,k,'FAILED '+e
with cf.ThreadPoolExecutor(4) as ex:
    for x in ex.map(dl,J): print(*x,flush=True)
print('END',flush=True)
