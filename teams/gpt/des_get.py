from des_tap import *
from lens_download import inventory,unpack,retrieve,options,ThreadPoolExecutor,collections,json,os
from slide_fetch import kinds
import slide_fetch as sf
import re
sf.R=D
def num(r,k,x=0):
    try:return float(r[k] or x)
    except (KeyError,ValueError):return x
def rows():
    return [dict(r,table=f.stem) for f in [D/(s+'.csv') for s in ['two_body_orbit','two_body_orbit_supp','multiple_orbits']] if f.exists() for r in csv.DictReader(open(f))]
def pick():
    q=sorted(rows(),key=lambda r:(r['table']!='two_body_orbit',-num(r,'significance')))
    return list({r['source_id']:r for r in q[::-1] if num(r,'period')<150}.values())
def ticmatch(a,key):
    path=D/(key+'.json')
    req=dict(service='Mast.Tic.Crossmatch',params=dict(raColumn='ra',decColumn='dec',radius=4/3600),format='json',pagesize=50000,page=1,data=dict(fields=[dict(name='ra',type='float'),dict(name='dec',type='float'),dict(name='serial',type='int')],data=[dict(ra=float(r['ra_g']),dec=float(r['dec_g']),serial=i) for i,r in enumerate(a)]))
    if not path.exists():
        r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=(25,300))
        r.raise_for_status();r.json();path.write_bytes(r.content)
    matches=collections.defaultdict(list)
    for z in json.loads(path.read_bytes())['data']:
        i=int(z['serial'])
        assert abs(num(a[i],'ra_g')-z['ra'])<1e-6
        if z['dstArcSec']<3 and z['Tmag'] is not None and abs(z['Tmag']-num(a[i],'gmag'))<3:matches[i].append((z['dstArcSec'],str(z['MatchID'])))
    return {r['source_id']:min(matches[i])[1] for i,r in enumerate(a) if matches[i]}
def mast():
    a=sorted(pick(),key=lambda r:r['source_id']);print('sample',len(a),flush=True)
    ids=ticmatch(a,'tic'+str(len(a)))
    print('matched',len(ids),flush=True)
    items=inventory(list(ids.values()),'desinv'+str(len(ids)))
    by=collections.defaultdict(list)
    for o in items:by[o['target_name']].append(o)
    todo=[];data={}
    for r in a:
        s=r['source_id'];tic=ids.get(s,'')
        obs=unpack(by[tic])
        if not obs:fail(s,'TESS','no standard curve or no TIC')
        q=list(options(dict(tic=tic,obs=json.dumps(obs))))
        data[s]=dict(tic=tic,items=q);todo+=q
    (D/'mast.json').write_text(json.dumps(data))
    print('files',len(todo),flush=True)
    old=json.loads(Path('cache/length/oldfiles.json').read_text())
    with ThreadPoolExecutor(5) as pool:list(pool.map(lambda item:retrieve(item,1),[v for v in todo if v[-1] not in old]))
def epochs():
    ids=[r['source_id'] for r in sorted(pick(),key=lambda r:-num(r,'significance'))]
    print('epochs',len(ids),flush=True)
    for j in range(0,len(ids),3):
        q=ids[j:j+3];sf.get(q,kinds[:2])
        for s in q:
            for k in kinds[:2]:
                if not sf.path(s,k).exists():fail(s,k,'absent after request')
if __name__=='__main__':
    if 'epochs' in sys.argv:epochs()
    else:mast()
