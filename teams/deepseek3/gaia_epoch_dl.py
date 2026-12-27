import requests, time, os, sys
from pathlib import Path

OUT = Path('teams/deepseek3/cache/epoch')
OUT.mkdir(parents=True, exist_ok=True)
SIDS = sys.argv[1:]
if not SIDS:
    SIDS = ['427087807010098048']

for sid in SIDS:
    dest = OUT / f'{sid}_EPOCH_PHOTOMETRY.csv'
    if dest.exists() and dest.stat().st_size > 1000:
        print(sid, 'exists', dest.stat().st_size, flush=True)
        continue
    params = dict(ID=f'Gaia DR4 {sid}', RETRIEVAL_TYPE='EPOCH_PHOTOMETRY', FORMAT='CSV')
    t0 = time.time()
    for k in range(4):
        try:
            r = requests.get('https://gea.esac.esa.int/data-server/data', params=params, timeout=240)
            print(sid, 'try', k, r.status_code, len(r.content), round(time.time() - t0, 1), 's', flush=True)
            if r.status_code == 200 and len(r.content) > 1000:
                dest.write_bytes(r.content)
                print('saved', dest, r.text[:200].replace('\n', ' | '), flush=True)
                break
            else:
                print(r.text[:300], flush=True)
        except Exception as e:
            print('err', repr(e)[:200], flush=True)
        time.sleep(5 * (k + 1))
    else:
        print('FAILED', sid, flush=True)
