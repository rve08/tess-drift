from k280_data import *
import r5_get as g
def get(r):
    s=r['sequence_number']
    fn=r['obs_id']+'.fits'
    uri=f'mast:HLSP/qlp/s{s:04d}/0000/0002/8032/1964/'+fn
    g.task(((tic,s,'qlp'),dict(productFilename=fn,dataURI=uri)))
with ThreadPoolExecutor(4) as pool:list(pool.map(get,[x for x in d.inventory() if x['provenance_name']=='QLP']))
