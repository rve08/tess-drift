import csv,requests,io,zipfile,sys,time,json
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
R=Path('cache/slide')
R.mkdir(exist_ok=True)
L=list(csv.DictReader(open('../claude/shared/speed_leads_without_gaia_orbit.csv')))
C=['155168028','30745962']
ids={r['gaia_dr4']:r for r in L}
kinds=['EPOCH_ASTROMETRY','EPOCH_PHOTOMETRY','EPOCH_PARAMETERS_RVS_SINGLE']
def path(s,k):return R/(s+'_'+k+'.csv')
def unpack(content,sids):
    z=zipfile.ZipFile(io.BytesIO(content))
    for fn in z.namelist():
        k=next((k for k in kinds if k in fn),None)
        s=next((s for s in sids if s in fn),None)
        if k and s:
            a=z.read(fn)
            if a.startswith((b'solution_id',b'source_id')) and len(a.splitlines())>1:
                path(s,k).write_bytes(a)
def get(batch,types):
    if all(path(s,k).exists() for s in batch for k in types):return
    start=time.monotonic()
    url='https://gea.esac.esa.int/data-server/data?ID='+','.join(batch)
    for i in range(2):
        try:
            r=requests.get(url,params=dict(RELEASE='Gaia DR4',RETRIEVAL_TYPE=','.join(types),FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=200)
            if not r.content.startswith(b'PK'):
                if len(batch)==len(types)==1 and r.content.startswith((b'solution_id',b'source_id')):
                    path(batch[0],types[0]).write_bytes(r.content)
                else:raise ValueError((r.status_code,r.content[:140]))
            else:unpack(r.content,batch)
            count=sum(path(s,k).exists() for s in batch for k in types)
            print(batch[0],len(types),types[0],count,round(time.monotonic()-start,1),flush=True)
            return
        except Exception as e:
            print(batch[0],types,str(e)[:175],flush=True)
            if len(types)>1:break
            time.sleep(2)
def control():
    for k in kinds:unpack((Path('../gemini/cache/hidden')/(k+'.zip')).read_bytes(),list(ids))
def groups():
    stars=sorted([s for s in ids if ids[s]['tic'] not in C],key=int)
    return [stars[j:j+3] for j in range(0,len(stars),3)]
if __name__=='__main__':
    control()
    batch=groups()
    print('cache',len(list(R.glob('*.csv'))),flush=True)
    with ThreadPoolExecutor(2) as pool:
        tests=[pool.submit(get,batch[0],kinds),pool.submit(get,batch[1],kinds[:1])]
        for task in tests:task.result()
        combo=all(path(s,k).exists() for s in batch[0] for k in kinds)
        print('combined',combo,flush=True)
        for task in as_completed([pool.submit(get,v,ks) for v in batch for ks in ([kinds] if combo else [[k] for k in kinds])]):task.result()
        todo=[(v,[k]) for v in batch for k in kinds if not all(path(s,k).exists() for s in v)]
        for task in as_completed([pool.submit(get,*z) for z in todo]):task.result()
    print('missing',[(s,k) for s in ids for k in kinds if not path(s,k).exists()])
