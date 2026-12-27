from e4_get import *
from lens_download import urls,folder,ThreadPoolExecutor
def fetch(f):
 t,j=f.stem.split('_');k=int(j)
 name=f'hlsp_qlp_tess_ffi_s{k:04d}-{t.zfill(16)}_tess_v01_llc.fits'
 if (folder/name).exists() or (D/name).exists():return
 try:
    a=requests.get(urls([t,k,'qlp',name])[1],timeout=70);a.raise_for_status()
    (D/name).write_bytes(a.content)
 except Exception as e:fail(T.index(t),'e4 QLP '+j,e)
with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,D.glob('*_*.zip')))
