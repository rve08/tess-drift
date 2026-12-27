import pandas as pd, requests, pathlib, time
D=pd.read_csv('teams/deepseek2/cache/v498_mast_products.csv')
m=(D.provenance_name=='SPOC') & D.dataURL.astype(str).str.endswith('-s_lc.fits')
d=D[m].copy(); print(len(d)); print(d[['sequence_number','t_exptime','dataURL']].to_string(index=False))
out=pathlib.Path('teams/deepseek2/cache/v498/lc'); out.mkdir(parents=True,exist_ok=True)
for _,r in d.iterrows():
    fn=r.dataURL.split('/')[-1]; dest=out/fn
    if dest.exists() and dest.stat().st_size>10000: print('skip',fn); continue
    url='https://mast.stsci.edu/api/v0.1/Download/file?uri='+requests.utils.quote(r.dataURL,safe='')
    for k in range(4):
        try:
            rr=requests.get(url,timeout=120); print(fn,rr.status_code,len(rr.content),rr.content[:6]); rr.raise_for_status();
            if rr.content[:6]!=b'SIMPLE': raise IOError('not fits')
            dest.write_bytes(rr.content); break
        except Exception as e: print('retry',e); time.sleep(3)
