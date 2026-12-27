"""Isolated target list, observation metadata and storage for the blind extension."""
import csv, json, requests
from inventory import base,cache as pilot_cache,stars as pilot

cache=pilot_cache/'extended'
with (base.parents[1]/'data/extended.csv').open(newline='') as f:
    stars=list(csv.DictReader(f))
ids={s['tic'] for s in stars}
assert len(stars)==len(ids)==311 and ids.isdisjoint(s['tic'] for s in pilot)
assert all(t.isdecimal() for t in ids)

def inventory():
    cache.mkdir(exist_ok=True)
    req=dict(service='Mast.Caom.Filtered',format='json',pagesize=20000,page=1,
             params=dict(columns='obs_id,target_name,sequence_number,t_exptime,provenance_name,obsid',
                         filters=[dict(paramName='obs_collection',values=['TESS']),
                                  dict(paramName='provenance_name',values=['SPOC']),
                                  dict(paramName='target_name',values=[r['tic'] for r in stars])]))
    r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=90)
    r.raise_for_status()
    obj=r.json()
    print(obj.get('status'),obj.get('paging'),obj.get('msg'))
    assert obj['status']=='COMPLETE' and len(obj['data'])==obj['paging']['rowsFiltered']
    assert all(o['target_name'] in ids and o['provenance_name']=='SPOC' for o in obj['data'])
    (cache/'obs.json').write_bytes(r.content)
    import fetch
    fetch.cache,fetch.stars=cache,stars
    obs=fetch.products()
    print(len(obs),'products',len(set(o['target_name'] for o in obs)),'TICs')
    assert len(set((o['target_name'],o['sequence_number']) for o in obs))==len(obs)
if __name__=='__main__': inventory()
