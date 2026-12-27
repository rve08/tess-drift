from des_get import *
import zipfile
base='https://mast.stsci.edu/tesscut/api/v0.1/'
def query(r):
    s=r['source_id'];params=dict(ra=num(r,'ra_g'),dec=num(r,'dec_g'));f=D/(s+'.json')
    try:
        if not f.exists():
            ans=requests.get(base+'sector',params=params,timeout=140);ans.raise_for_status()
            ans.json();f.write_bytes(ans.content)
        secs=sorted(set(int(a['sector']) for a in json.loads(f.read_bytes())['results'] if int(a['sector'])<=105))
        if not secs:fail(s,'TESSCut','no coverage')
        print(s,len(secs),flush=True)
        return [(s,k,params) for k in secs]
    except Exception as e:fail(s,'TESSCut',e);return []
def fetch(v):
    s,k,p=v;f=D/f'{s}_{k}.zip'
    if f.exists():return
    try:
        a=requests.get(base+'astrocut',params=dict(p,sector=k,x=9,y=9,units='px'),timeout=240)
        a.raise_for_status()
        if not a.content.startswith(b'PK'):raise ValueError(a.text[:160])
        f.write_bytes(a.content)
        print(s,k,len(a.content),flush=True)
    except Exception as e:fail(s,'TESSCut '+str(k),e)
if __name__=='__main__':
    items=json.loads((D/'mast.json').read_text())
    with ThreadPoolExecutor(2) as pool:
        a=list(pool.map(query,[r for r in pick() if not items[r['source_id']]['items']]))
        todo=[v for q in a for v in q]
        print('total',len(todo),flush=True)
        list(pool.map(fetch,todo))
