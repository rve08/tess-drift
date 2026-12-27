"""Gaia DR4 per-visit velocities of both stars (ESA bulk files RvsEpochParametersDouble, small), kept for the eclipsing pairs only."""
import os, io, sys, time, threading, numpy as np, pyarrow as pa, pyarrow.parquet as pq, requests
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/tess-drift/bulk/'; B='https://cdn.gea.esac.esa.int/Gaia/gdr4/Spectroscopy/RvsEpochParametersDouble/'; ids=np.unique(np.load(W+'ids_eb.npy').astype(np.int64)); os.makedirs(W+'rvd',exist_ok=True)
L=[l.strip().split('\t')[0][2:] for l in open(W+'rvd_sizes.txt') if 'parquet' in l]; t0=time.time(); st=dict(f=0,b=0,rows=0,all=0); lk=threading.Lock(); S=threading.local()
if len(sys.argv)>1: L=L[:int(sys.argv[1])]
def one(p):
    o=W+'rvd/'+os.path.basename(p).replace('.parquet','.npz')
    if os.path.exists(o): return
    for k in range(5):
        try:
            if not hasattr(S,'s'): S.s=requests.Session()
            r=S.s.get(B+p,timeout=120); r.raise_for_status(); t=pq.read_table(io.BytesIO(r.content)); s=t['source_id'].to_numpy(); i=np.searchsorted(ids,s); i[i==len(ids)]=0; m=ids[i]==s; t=t.filter(pa.array(m)); d={}
            for c in t.column_names:
                x=t[c]
                if pa.types.is_list(x.type) or pa.types.is_string(x.type): continue
                y=x.to_numpy(zero_copy_only=False)
                if y.dtype==object: y=np.array([np.nan if v is None else float(v) for v in y])
                d[c]=y
            np.savez(o+'.tmp.npz',**d); os.replace(o+'.tmp.npz',o)
            with lk:
                st['f']+=1; st['b']+=len(r.content); st['rows']+=int(m.sum()); st['all']+=len(s)
                if st['f'] in (1,3) or st['f']%300==0: print(st,'%.0f s'%(time.time()-t0),list(d)[:60] if st['f']==1 else '',flush=True)
            return
        except Exception as e: err=repr(e)[:150]; time.sleep(2*(k+1))
    print('FAILED',p,err,flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(one,L))
print('done',st,'%.0f s'%(time.time()-t0))
