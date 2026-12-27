import r5_data as d
d.ids=['219469945','308731030','459333241']
d.root=d.base/'cache'/'laps'
d.root.mkdir(exist_ok=True)
import r5_get as g
from r5_data import root,ids,read,save,np,fits,ThreadPoolExecutor
stars={r['tic']:r for r in read('../claude/shared/quad_laps.csv') if r['tic'] in ids}
def files():
    for o in d.inventory():
        s=o['sequence_number']
        tic=o['target_name']
        name=o['obs_id']
        n=tic.zfill(16)
        path='/'.join(n[i:i+4] for i in range(0,16,4))
        if o['provenance_name']=='SPOC' and name.endswith('-s') and o['t_exptime']==120:
            fn=name+'_lc.fits'
            uri='mast:TESS/product/'+fn
            tag='spoc'
        elif o['provenance_name']=='QLP' and name.endswith('_llc'):
            fn=name+'.fits'
            uri=f'mast:HLSP/qlp/s{s:04d}/{path}/'+fn
            tag='qlp'
        elif o['provenance_name']=='TESS-SPOC' and name.endswith('_tp'):
            fn=name[:-3]+'_lc.fits'
            uri=f'mast:HLSP/tess-spoc/s{s:04d}/target/{path}/'+fn
            tag='ffi'
        else:continue
        yield (tic,s,tag),dict(productFilename=fn,dataURI=uri)
if __name__=='__main__':
    items=sorted(files())
    print([x[0] for x in items],flush=True)
    with ThreadPoolExecutor(5) as pool:list(pool.map(g.task,items))
    print('missing',[k for k,r in items if not (root/r['productFilename']).exists()])
