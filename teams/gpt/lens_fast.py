from lens_pool import *
import json
a=pool()
req=dict(service='Mast.Tic.Crossmatch',params=dict(raColumn='ra',decColumn='dec',radius=4/3600),format='json',pagesize=50000,page=1,data=dict(fields=[dict(name='ra',type='float'),dict(name='dec',type='float'),dict(name='serial',type='int')],data=[dict(ra=float(r['ra']),dec=float(r['dec']),serial=i) for i,r in enumerate(a)]))
if __name__=='__main__':
    r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=(25,300))
    print(r.status_code,len(r.content),r.text[:250],flush=True)
    (L/'fast.json').write_bytes(r.content)
    d=r.json();print(len(d['data']),str(d['data'][0])[:470])
