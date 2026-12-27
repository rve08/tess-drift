from tight_get import *
import des_cut as cut, lens_download as ld, requests
cut.D=D
data=json.loads((D/'local.json').read_text())
known=json.loads((D/'shared.json').read_text())
def process(r):
 s=r['source_id'];t=data[s]['tic'];a={k:[t,k,tag,name] for _,k,tag,name in data[s]['items']}
 q=cut.query(r)
 for _,k,params in q:
    if k in a or not t:continue
    name=f'hlsp_qlp_tess_ffi_s{k:04d}-{t.zfill(16)}_tess_v01_llc.fits'
    item=[t,k,'qlp',name];f=ld.folder/name
    if not f.exists():
        try:
            ans=requests.get(ld.urls(item)[1],timeout=45)
            if ans.content.startswith(b'SIMPLE  =') and len(ans.content)%2880==0:f.write_bytes(ans.content)
            else:cut.fail(s,'QLP '+str(k),ans.status_code)
        except Exception as e:cut.fail(s,'QLP '+str(k),e)
    if f.exists():a[k]=item
 if not a:
    for v in q:cut.fetch(v)
 data[s]['items']=list(a.values())
 (D/(s+'.ready')).write_text(json.dumps(data[s]))
 print('ready',s,len(a),flush=True)
(D/'mast.json').write_text(json.dumps(data))
with dg.ThreadPoolExecutor(5) as pool:list(pool.map(process,[r for r in pick() if not (D/(r['source_id']+'.ready')).exists()]))
