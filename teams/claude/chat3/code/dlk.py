import urllib.request,urllib.parse,sys,os,time,zipfile,io
from concurrent.futures import ThreadPoolExecutor
def get(a):
    sid,typ=a;f=f'{sid}_{typ}.csv'
    if os.path.exists(f) and os.path.getsize(f)>300:return
    u='https://gea.esac.esa.int/data-server/data?'+urllib.parse.urlencode(dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE=typ,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'))
    for k in range(5):
        try:
            b=urllib.request.urlopen(u,timeout=280).read()
            if b[:2]==b'PK':z=zipfile.ZipFile(io.BytesIO(b));b=z.read(z.namelist()[0])
            if b[:11]==b'solution_id':open(f,'wb').write(b);print(f,len(b),flush=True);return
            e=b[:80]
        except Exception as x:e=repr(x)[:80]
        time.sleep(8+8*k)
    print('FAILED',f,e,flush=True)
if __name__=='__main__':
    J=[(s,t) for s in sys.argv[1:] for t in('EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_ASTROMETRY')]
    with ThreadPoolExecutor(2) as ex:list(ex.map(get,J))
    print('DONE')
