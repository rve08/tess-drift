import fetch,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def acquire(tic):
    fetch.cache=Path('cache')/tic
    fetch.cache.mkdir(exist_ok=True)
    obs=[o for src in ('cache/extended/obs.json','cache/obs.json') for o in json.loads(Path(src).read_bytes())['data'] if o['target_name']==tic and o['t_exptime']==120 and o['obs_id'].endswith('-s')]
    print([(o['sequence_number']) for o in obs],flush=True)
    with ThreadPoolExecutor(5) as pool:
        for fail in pool.map(fetch.download,obs):
            if fail: print(fail,flush=True)
if __name__=='__main__': acquire(sys.argv[1])
