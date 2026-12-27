import concurrent.futures as cf
import time
from pathlib import Path
import requests

OUT = Path('teams/deepseek3/cache/epoch')
OUT.mkdir(parents=True, exist_ok=True)

# brightest / nearest Gaia neighbours around the target (from the 72-arcsec cone)
SIDS = [
    '427087807010098048',  # target
    '427087772650361344',  # 15.13 arcsec, G 15.70
    '427087807010092416',  # 30.61 arcsec, G 15.55
    '427087807010100864',  # 19.31 arcsec, G 16.85
    '427087807010095232',  # 16.97 arcsec, G 17.85
    '427087807013837952',  # 7.38 arcsec, G 18.67
    '427087807013837824',  # 7.48 arcsec, G 18.71
    '427087807010099200',  # 26.48 arcsec, G 17.55
    '427087978808787712',  # 46.4 arcsec, G 14.95
    '427087841369837952',  # 65.6 arcsec, G 15.07
]

def fetch(sid):
    dest = OUT / f'{sid}_EPOCH_PHOTOMETRY.csv'
    if dest.exists() and dest.stat().st_size > 1000:
        return sid, 'exists', dest.stat().st_size
    params = dict(ID=f'Gaia DR4 {sid}', RETRIEVAL_TYPE='EPOCH_PHOTOMETRY', FORMAT='CSV')
    t0 = time.time()
    for k in range(4):
        try:
            r = requests.get('https://gea.esac.esa.int/data-server/data', params=params, timeout=240)
            print(sid, 'try', k, r.status_code, len(r.content), round(time.time() - t0, 1), 's', flush=True)
            if r.status_code == 200 and len(r.content) > 1000 and b'solution_id' in r.content[:500]:
                dest.write_bytes(r.content)
                return sid, 'saved', len(r.content)
            print('bad response', r.text[:200], flush=True)
        except Exception as e:
            print('err', repr(e)[:200], flush=True)
        time.sleep(5 * (k + 1))
    return sid, 'FAILED', 0

with cf.ThreadPoolExecutor(max_workers=2) as ex:
    for res in ex.map(fetch, SIDS):
        print('DONE', res, flush=True)
