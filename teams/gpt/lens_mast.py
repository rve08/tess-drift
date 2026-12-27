from others_get import *
import json,shutil
import tri_get as tr
L.mkdir(exist_ok=True)
def inventory(ids,key):
    path=L/(key+'.json')
    if not path.exists():
        req=dict(service='Mast.Caom.Filtered',params=dict(columns='obs_id,target_name,sequence_number,t_exptime,provenance_name,obsid,t_min,t_max',filters=[dict(paramName='obs_collection',values=['TESS','HLSP']),dict(paramName='target_name',values=list(ids)),dict(paramName='provenance_name',values=['QLP','SPOC','TESS-SPOC'])]),format='json',pagesize=100000,page=1)
        r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=(25,320))
        r.raise_for_status()
        d=r.json()
        if d['status']!='COMPLETE' or len(d['data'])!=d['paging']['rowsFiltered']:raise ValueError(r.text[:300])
        path.write_bytes(r.content)
    data=json.loads(path.read_bytes())['data']
    print(key,len(ids),len(data),flush=True)
    return data
def dist(items):
    for tic in set(i['target_name'] for i in items):
        d=tr.setup(tic)
        if not (d/'obs.json').exists():
            a=[r for r in items if r['target_name']==tic]
            (d/'obs.json').write_text(json.dumps(dict(data=a,paging=dict(rowsFiltered=len(a)),status='COMPLETE')))
def other():
    items=inventory(stars,'otherobs')
    dist(items)
    for tic in stars:
        if not (tr.setup(tic)/'obs.json').exists():err(tic,'MAST','no observations');continue
        obs=list(tr.products(tic))
        print(tic,[(k[1],k[2]) for k,f,v in obs],flush=True)
        with ThreadPoolExecutor(5) as pool:list(pool.map(tr.l.g.task,[(k,v) for k,f,v in obs]))
        for k,f,v in obs:
            if not f.exists():err(tic,'MAST',f.name)
if __name__=='__main__':other()
