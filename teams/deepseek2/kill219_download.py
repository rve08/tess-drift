import pandas as pd, pathlib, requests,time
from astropy.io import fits
import numpy as np,sys
sys.path.insert(0,'teams/claude/chat4/qlp_clock'); from qlp_time import true_time
d=pd.read_csv('teams/deepseek2/cache/kill219_products.csv'); d=d[(d.provenance_name=='TESS-SPOC') | (d.provenance_name=='QLP')]
root=pathlib.Path('teams/deepseek2/cache/kill219'); root.mkdir(exist_ok=True)
for _,r in d.iterrows():
 fn=r.dataURL.split('/')[-1]; dest=root/fn
 if dest.exists() and dest.stat().st_size>20000: continue
 url='https://mast.stsci.edu/api/v0.1/Download/file?uri='+requests.utils.quote(r.dataURL,safe='')
 rr=requests.get(url,timeout=120); rr.raise_for_status(); dest.write_bytes(rr.content); print('dl',r.provenance_name,r.sequence_number,len(rr.content))
print('files',len(list(root.glob('*.fits'))))
