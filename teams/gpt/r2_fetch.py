"""Additional public data for source attribution. Max five simultaneous calls."""
from fetch import cache,products,tls
from inventory import base
import csv,json,requests,sys,time
from concurrent.futures import ThreadPoolExecutor
out=cache/'r2'
out.mkdir(exist_ok=True)
short=list(csv.DictReader((base.parents[1]/'shortlist.csv').open()))
tics=[s['tic'] for s in short]
def get(s):
    tic=s['tic']
    file=out/(tic+'.json')
    if file.exists():return
    req=dict(service='Mast.Catalogs.Tic.Cone',format='json',pagesize=10000,page=1,
             params=dict(ra=float(s['ra']),dec=float(s['dec']),radius=0.05))
    r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=100)
    r.raise_for_status()
    obj=r.json()
    if obj.get('status')!='COMPLETE' or not obj.get('data'):raise ValueError(r.text[:350])
    assert len(obj['data'])==obj['paging']['rowsFiltered']
    file.write_bytes(r.content)
    return (tic,len(obj['data']))
def pixels(o):
    name=o['obs_id']+'_tp.fits'
    file=out/name
    if file.exists():return
    if not hasattr(tls,'session'):tls.session=requests.Session()
    tid=o['target_name'].zfill(16)
    path='/'.join(tid[i:i+4] for i in range(0,16,4))
    url=f"https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s{o['sequence_number']:04d}/{path}/{name}"
    r=tls.session.get(url,timeout=100)
    r.raise_for_status()
    assert r.content.startswith(b'SIMPLE  =') and len(r.content)%2880==0
    file.write_bytes(r.content)
    return (name,len(r.content))
def attempt(item):
    for i in range(2):
        try:return (get if 'tic' in item else pixels)(item)
        except Exception as exc:
            print(item.get('tic',item.get('obs_id')),exc,flush=True)
            time.sleep(2)
    return 'FAILED'
if __name__=='__main__':
    items=products()
    targets=short[:1] if '--test' in sys.argv else short
    work=list(targets)
    for s in targets:
        obs=[o for o in items if o['target_name']==s['tic']]
        work.extend([obs[0],obs[-1]])
    with ThreadPoolExecutor(5) as pool:
        for x in pool.map(attempt,work):print(x,flush=True)
