from lens_inventory import *
import os,threading
from datetime import datetime
import concurrent.futures as cf
folder=L/'lc';folder.mkdir(exist_ok=True)
local=threading.local()
def options(r):
    for sec,d in sorted(json.loads(r['obs']).items(),key=lambda z:int(z[0])):
        for tag in ['qlp','ffi','spoc']:
            if tag in d:
                yield r['tic'],int(sec),tag,d[tag][0]
                break
def existing():
    wanted={}
    for root,dirs,files in os.walk('..'):
        dirs[:]=[d for d in dirs if not d.startswith('.')]
        for f in files:
            if f.endswith(('_llc.fits','_lc.fits')):wanted[f]=str(Path(root)/f)
    (L/'oldfiles.json').write_text(json.dumps(wanted))
    return wanted
def urls(item):
    tic,s,tag,fn=item
    id=tic.zfill(16);path='/'.join(id[i:i+4] for i in range(0,16,4))
    if tag=='qlp':path=f'qlp/s{s:04d}/{path}/{fn}'
    elif tag=='ffi':path=f'tess-spoc/s{s:04d}/target/{path}/{fn}'
    else:return [f'https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s{s:04d}/{path}/{fn}','https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/'+fn]
    return ['https://archive.stsci.edu/hlsps/'+path,'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/'+path]
def retrieve(item,which=0):
    dest=folder/item[-1]
    if dest.exists():return True
    if not hasattr(local,'session'):local.session=requests.Session()
    choices=urls(item)
    for n in [which,1-which,which]:
        try:
            t=time.monotonic()
            a=local.session.get(choices[n],timeout=(15,100))
            a.raise_for_status()
            if not a.content.startswith(b'SIMPLE  =') or len(a.content)%2880!=0:raise ValueError(a.content[:120])
            tmp=dest.with_suffix('.part');tmp.write_bytes(a.content);tmp.replace(dest)
            print('ok',item[0],item[1],n,round(time.monotonic()-t,2),flush=True)
            return True
        except Exception as e:
            exc=str(e)[:160];print('retry',item[0],item[1],n,exc,flush=True)
            time.sleep(1)
    err(item[0],'TESS '+str(item[1]),exc)
    return False
def main():
    old=existing();seen=set()
    with cf.ThreadPoolExecutor(5) as pool:
        while True:
            final=Path('length_selection.csv').exists()
            f='length_selection.csv' if final else L/'observed.csv'
            rows=list(csv.DictReader(open(f)))
            if final:targets=rows
            else:targets=[r for r in rows if r['group']=='survey'][:250]+[r for r in rows if r['tic']=='450662599']
            work=[v for r in targets for v in options(r) if v[-1] not in seen and v[-1] not in old]
            print('queue',len(targets),len(work),datetime.now(),flush=True)
            while work:
                n=5 if Path('length_selection.csv').exists() else 2
                todo=work[:n];work=work[n:]
                futures=[pool.submit(retrieve,v,1) for v in todo]
                for f in futures:f.result()
                seen.update(v[-1] for v in todo)
            if final:break
            time.sleep(10)
if __name__=='__main__':main()
