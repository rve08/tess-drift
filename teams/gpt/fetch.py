"""Fetch only sector-level SPOC two-minute products with at most five requests."""
from inventory import cache, stars
from concurrent.futures import ThreadPoolExecutor
from threading import local
import requests, json, time, csv

def products():
    obs=json.loads((cache/'obs.json').read_bytes())['data']
    order={s['tic']:i for i,s in enumerate(stars)}
    return sorted([o for o in obs if o['t_exptime']==120 and o['obs_id'].endswith('-s')],
                  key=lambda o:(order[o['target_name']],o['sequence_number']))

def filename(o):
    return cache/(o['obs_id']+'_lc.fits')

tls=local()
def download(o):
    file=filename(o)
    if file.exists(): return None
    if not hasattr(tls,'session'): tls.session=requests.Session()
    tid=o['target_name'].zfill(16)
    path='/'.join(tid[i:i+4] for i in range(0,16,4))
    url=f"https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s{o['sequence_number']:04d}/{path}/{file.name}"
    alt='https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/'+file.name
    for i in range(4):
        try:
            r=tls.session.get(url if i<2 else alt,timeout=(12,45))
            r.raise_for_status()
            if not r.content.startswith(b'SIMPLE  =') or len(r.content)%2880:
                raise ValueError('incomplete or invalid FITS')
            file.write_bytes(r.content)
            return None
        except Exception as e:
            reason=str(e).split('?')[0]
            time.sleep(2**i)
    return o['target_name'],o['sequence_number'],file.name,reason

if __name__=='__main__':
    items=products()
    assert len(set((o['target_name'],o['sequence_number']) for o in items))==len(items)
    with ThreadPoolExecutor(5) as pool, (cache/'download_errors.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['tic','sector','file','error'])
        for i,error in enumerate(pool.map(download,items),1):
            if error: writer.writerow(error); print(error,flush=True)
            if i%50==0 or i==len(items): print(i,len(items),time.ctime(),flush=True)
