import sys;sys.path.insert(0,'/home/claude/rv/ob')
import dep2;from dep2 import *
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    out=D+'times.json';O=json.load(open(out)) if os.path.exists(out) else {};K=[s['key'] for s in ST if s['key'] not in O and len(glob.glob(D+f"lc/{s['key']}/s0*.fits"))>=1]
    with ProcessPoolExecutor(2) as ex:
        for k,z in [(k,ex.submit(dep2.study,k,False)) for k in K]:
            try: O[k]=z.result()
            except Exception as e: print(k,'FAIL',repr(e)[:100],flush=True)
    json.dump(O,open(out,'w'));print(len(O))
