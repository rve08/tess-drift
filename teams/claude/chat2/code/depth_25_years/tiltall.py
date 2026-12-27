"""the tipping model on every pair with TESS and ASAS-3 light, controls first; saved after every star"""
import sys;sys.path.insert(0,'/home/claude/rv/dep')
from tilt import *
from concurrent.futures import ProcessPoolExecutor,as_completed
def go(k):
    try: return fit(k,seeds=8)
    except Exception as e: return dict(key=k,fail=repr(e)[:120])
if __name__=='__main__':
    f=D+'tiltall.jsonl';have={json.loads(l)['key'] for l in open(f)} if os.path.exists(f) else set()
    K=[k for p in 'KA' for k in ST if SB[k]['part']==p and k not in have];print(len(K),flush=True)
    with ProcessPoolExecutor(2) as ex, open(f,'a') as h:
        for z in as_completed([ex.submit(go,k) for k in K]): h.write(json.dumps(z.result())+'\n');h.flush()
