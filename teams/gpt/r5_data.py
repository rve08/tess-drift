from r3_fit import *
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
import requests,json
ids=['32000625','396486931']
stars={r['tic']:r for r in read('../../data/extended.csv') if r['tic'] in ids}
diag={r['tic']:r for r in read('diagnostics_extended.csv') if r['tic'] in ids}
times=[r for r in read('times_extended.csv') if r['tic'] in ids]
root=base/'cache'/'r5'
root.mkdir(exist_ok=True)
def mast(name,svc,pars):
    path=root/(name+'.json')
    if not path.exists():
        req=dict(service=svc,params=pars,format='json',pagesize=50000,page=1)
        r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=100)
        r.raise_for_status()
        j=r.json()
        if j.get('status')!='COMPLETE':raise ValueError(r.text[:400])
        assert len(j['data'])==j['paging']['rowsFiltered']
        path.write_bytes(r.content)
    return json.loads(path.read_bytes())['data']
def inventory():
    return mast('obs','Mast.Caom.Filtered',dict(columns='obs_id,target_name,sequence_number,t_exptime,provenance_name,obsid,t_min,t_max',
         filters=[dict(paramName='obs_collection',values=['TESS','HLSP']),dict(paramName='target_name',values=ids)]))
def getlist():
    return mast('products','Mast.Caom.Products',dict(obsid=','.join(str(r['obsid']) for r in inventory() if r['provenance_name'] in ['QLP','TESS-SPOC','SPOC'])))
if __name__=='__main__':
    a=inventory()
    for tic in ids:
        for prov in set(r['provenance_name'] for r in a if r['target_name']==tic):
            b=[r for r in a if r['target_name']==tic and r['provenance_name']==prov]
            print(tic,prov,len(b),b[0]['obs_id'],sorted(set(r['sequence_number'] or 0 for r in b)),flush=True)
    b=getlist()
    print(len(b),b[0])
