import csv, json, requests
from pathlib import Path
base = Path(__file__).resolve().parent
cache = base / 'cache'
stars = list(csv.DictReader((base.parents[1] / 'data/pilot.csv').open()))
if __name__ == '__main__':
    req = dict(service='Mast.Caom.Filtered',format='json',pagesize=20000,page=1,
               params=dict(columns='obs_id,target_name,sequence_number,t_exptime,provenance_name,obsid',
                           filters=[dict(paramName='obs_collection', values=['TESS']),
                                    dict(paramName='provenance_name', values=['SPOC']),
                                    dict(paramName='target_name',values=[r['tic'] for r in stars])]))
    r = requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)}, timeout=90)
    print(r.status_code, r.text[:700])
    r.raise_for_status()
    obj = r.json()
    print(obj.get('paging'),len(obj['data']))
    if obj['status']=='COMPLETE':
        (cache/'obs.json').write_bytes(r.content)
