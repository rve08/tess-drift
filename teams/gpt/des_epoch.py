from des_get import *
import zipfile,io
old=json.loads((D/'found.json').read_text())
def loc(s,k):
    return Path(old.get(s+'_'+k,sf.path(s,k)))
def fetch(q,mode):
    k=mode
    url='https://gea.esac.esa.int/data-server/data'
    vals=','.join('Gaia DR4 '+s for s in q)
    try:
        r=requests.get(url,params=dict(ID=vals,RELEASE='Gaia DR4',RETRIEVAL_TYPE=mode,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=(30,230))
        if r.content.startswith(b'PK'):
            sf.unpack(r.content,q)
            print('ok',q[0],k,len(r.content),len(zipfile.ZipFile(io.BytesIO(r.content)).namelist()),sum(sf.path(s,j).exists() for j in kinds[:2] for s in q),flush=True)
        elif len(q)==1 and r.content.startswith((b'solution_id',b'source_id')):sf.path(q[0],k).write_bytes(r.content)
        else:raise ValueError((r.status_code,r.text[-390:]))
    except Exception as e:
        for s in q:fail(s,k,e)
def main():
    ids=[r['source_id'] for r in sorted(pick(),key=lambda r:-num(r,'significance'))]
    if 'test' in sys.argv:
        with ThreadPoolExecutor(2) as pool:list(pool.map(lambda p:fetch(*p),[(ids[:3],'ALL'),(ids[3:6],kinds[1])]))
        return
    for k in (['ALL'] if 'all' in sys.argv else kinds[1::-1]):
        todo=[s for s in ids if not (all(loc(s,h).exists() for h in kinds[:2]) if k=='ALL' else loc(s,k).exists())]
        print('need',k,len(todo),flush=True)
        with ThreadPoolExecutor(2) as pool:list(pool.map(lambda i:fetch(todo[i:i+3],k),range(0,len(todo),3)))
if __name__=='__main__':main()
