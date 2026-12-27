from r5_data import *
import re
def files():
    for r in getlist():
        name=r['productFilename']
        if not name.endswith(('_llc.fits','_lc.fits','_tp.fits')):continue
        tic=next((k for k in ids if k.zfill(16) in name),None)
        if not tic:continue
        s=int(re.search(r'[\-_]s(\d{4})',name)[1])
        prov='qlp' if name.startswith('hlsp_qlp') else 'ffi' if name.startswith('hlsp') else 'spoc'
        if prov=='spoc' and not '-s_' in name:continue
        if name.endswith('_tp.fits'):
            if s not in ({1,13,61,87,97} if tic==ids[0] else {18,26,52,73,86}):continue
            if prov=='ffi' and s!=86:continue
            prov='tp'
        yield (tic,s,prov),r
def task(z):
    (tic,s,prov),r=z
    path=root/r['productFilename']
    if path.exists():return
    uri=r['dataURI']
    if uri.startswith('mast:HLSP/'):
        alt='https://archive.stsci.edu/hlsps/'+uri.split('/',1)[1]
    else:
        d=tic.zfill(16)
        alt=f'https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s{s:04d}/'+'/'.join(d[j:j+4] for j in range(0,16,4))+'/'+path.name
    main='https://mast.stsci.edu/api/v0.1/Download/file?uri='+uri
    for url in [alt,main,alt,main]:
        try:
            q=requests.get(url,timeout=(12,55))
            q.raise_for_status()
            assert q.content.startswith(b'SIMPLE  =') and len(q.content)%2880==0
            path.write_bytes(q.content)
            return
        except Exception as exc:err=str(exc)[:155]
    print('failure',tic,s,prov,err,flush=True)
def index():return {k:root/r['productFilename'] for k,r in files()}
if __name__=='__main__':
    ff=sorted(files(),key=lambda z:(z[0][2]=='tp',z[0][2]=='spoc',z[0][1] not in [27,28,29,30,33,36,37,39,86,98]))
    assert len(ff)==len(index())
    print(len(ff),flush=True)
    with ThreadPoolExecutor(5) as pool:
        for i,v in enumerate(pool.map(task,ff)):
            if i%20==0:print(i,flush=True)
