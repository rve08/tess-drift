from no_tap import *
import zipfile,io,threading,concurrent.futures as cf
def get(ids,dir_,kind='EPOCH_PHOTOMETRY',style='comma'):
    dest=Path(dir_);dest.mkdir(exist_ok=True,parents=True)
    ids=[u for u in ids if not (dest/(u+'.csv')).exists()]
    if not ids:return
    assert 1<=len(ids)<=3 and all(i.isdigit() for i in ids)
    vals=['Gaia DR4 '+x for x in ids]
    params=dict(ID=','.join(vals) if style=='comma' else vals,RELEASE='Gaia DR4',RETRIEVAL_TYPE=kind,FORMAT='csv')
    r=requests.get('https://gea.esac.esa.int/data-server/data',params=params,timeout=(30,240))
    if r.status_code!=200:raise ValueError((r.status_code,r.text[:350]))
    data=r.content
    if data.startswith(b'PK'):
        z=zipfile.ZipFile(io.BytesIO(data));parts=[z.read(k) for k in z.namelist() if not k.endswith('/')]
    else:parts=[data]
    found=set()
    for part in parts:
        lines=part.decode('utf-8-sig').splitlines(keepends=True)
        if not lines or 'source_id' not in lines[0]:raise ValueError(str(part[:400]))
        idx=lines[0].strip().split(',').index('source_id')
        for u in ids:
            rows=[l for l in lines[1:] if l and l.split(',')[idx].strip('"')==u]
            if not rows:continue
            tmp=dest/(u+'.tmp');tmp.write_bytes((lines[0]+''.join(rows)).encode());tmp.replace(dest/(u+'.csv'));found.add(u)
    if found!=set(ids):raise ValueError(('missing',set(ids)-found))
    print('saved',ids,flush=True)
def batch(ids,folder,threads=2,style='comma'):
    pending=[u for u in ids if not (Path(folder)/(u+'.csv')).exists()]
    stop=threading.Event()
    def work(chunk):
        if stop.is_set():return
        try:get(chunk,folder,style=style)
        except Exception as e:
            stop.set()
            with open('failed.csv','a',newline='') as f:
                for u in chunk:
                    if not (Path(folder)/(u+'.csv')).exists():csv.writer(f).writerow([u,'','','ESA '+str(folder),str(e)[:250]])
            print('STOP',chunk,repr(e),flush=True)
    with cf.ThreadPoolExecutor(threads) as pool:list(pool.map(work,[pending[i:i+3] for i in range(0,len(pending),3)]))
    if stop.is_set():raise SystemExit(2)
if __name__=='__main__':
    batch([r['source_id'] for r in csv.DictReader(open('no_queue.csv'))],C/'epoch',int(sys.argv[1]) if len(sys.argv)>1 else 2,sys.argv[2] if len(sys.argv)>2 else 'comma')
