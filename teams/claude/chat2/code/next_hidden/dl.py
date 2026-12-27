
import json,requests,io,zipfile,os,time
from concurrent.futures import ThreadPoolExecutor
D='/home/claude/rv/nh/';pa=lambda s,k:f'{D}ep/{s}_{k}.csv'
def get(a):
    b,k=a;b=[s for s in b if not os.path.exists(pa(s,k))]
    if not b: return 'have'
    e=''
    for q in range(5):
        t=time.time()
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=','.join(b),RELEASE='Gaia DR4',RETRIEVAL_TYPE=k,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=300)
            if r.content[:2]==b'PK':
                z=zipfile.ZipFile(io.BytesIO(r.content));n=0
                for fn in z.namelist():
                    s=next((s for s in b if s in fn),None);c=z.read(fn)
                    if s and c[:11] in(b'solution_id',b'source_id,s'): open(pa(s,k),'wb').write(c);n+=1
                return f'{n} files {time.time()-t:.0f}s'
            if r.ok and len(b)==1 and r.content[:9]==b'solution_': open(pa(b[0],k),'wb').write(r.content);return 'one %.0fs'%(time.time()-t)
            e=str(r.status_code)+' %d '%len(r.content)+r.text[:60].replace('\n',' ')
            if r.status_code==200 and len(r.content)<400: return 'none '+e
        except Exception as x: e=repr(x)[:80]
        time.sleep(10+10*q)
    return 'FAIL '+e
def fetch(ids,kinds,log):
    J=[(ids[i:i+3],k) for i in range(0,len(ids),3) for k in kinds];lg=open(D+log,'a')
    with ThreadPoolExecutor(2) as p:
        for a,r in zip(J,p.map(get,J)): print(a[0][0],a[1],r,file=lg,flush=True)
    print('END',file=lg,flush=True)
def fetch4(ids,kinds,log,k=4):
    J=[(ids[i:i+3],q) for i in range(0,len(ids),3) for q in kinds];lg=open(D+log,'a')
    with ThreadPoolExecutor(k) as p:
        for a,r in zip(J,p.map(get,J)): print(a[0][0],a[1],r,file=lg,flush=True)
    print('END',file=lg,flush=True)
