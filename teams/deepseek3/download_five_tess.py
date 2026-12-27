import sys, os, io, json, time, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qlp_clock'))
from qlp_time import true_time

ROOT = 'teams/deepseek3'
CACHE = os.path.join(ROOT, 'cache', 'five_laps')
BAD = {14, 15, 80, 85, 100, 101, 102, 103, 104}
SEC = json.load(open(os.path.join(CACHE, 'sectors.json')))
COORD = {}
for line in open(os.path.join(ROOT, 'five_stars_coords.csv')).read().splitlines()[1:]:
    if line.strip():
        a = line.split(',')
        COORD[a[-1]] = (float(a[1]), float(a[2]))

def get(url, params, n=4):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code in (200, 404):
                return r
        except Exception:
            pass
        time.sleep(2 + 3 * i)
    return None

def one(args):
    tic, sec = args
    tic = str(tic)
    d = f'{int(tic):016d}'
    dd = '/'.join(d[i:i+4] for i in range(0, 16, 4))
    outd = os.path.join(CACHE, tic)
    os.makedirs(outd, exist_ok=True)
    # skip if any successful file exists for this sector
    if any(os.path.exists(os.path.join(outd, f'{x}_{sec}.npz')) for x in ('spoc', 'qlp')):
        return tic, sec, 'exists'
    ra, dec = COORD[tic]
    for x in ('spoc', 'qlp'):
        if x == 'spoc':
            u = f'mast:HLSP/tess-spoc/s{sec:04d}/target/{dd}/hlsp_tess-spoc_tess_phot_{d}-s{sec:04d}_tess_v1_lc.fits'
        else:
            u = f'mast:HLSP/qlp/s{sec:04d}/{dd}/hlsp_qlp_tess_ffi_s{sec:04d}-{d}_tess_v01_llc.fits'
        r = get('https://mast.stsci.edu/api/v0.1/Download/file', dict(uri=u))
        if r is None:
            continue
        if r.status_code != 200 or r.content[:6] != b'SIMPLE':
            continue
        try:
            hd = fits.open(io.BytesIO(r.content))[1].data
            cols = hd.columns.names
            t = np.asarray(hd['TIME'], float)
            y = np.asarray(hd['PDCSAP_FLUX'] if x == 'spoc' else hd['SAP_FLUX'], float)
            q = np.asarray(hd['QUALITY'])
            if x == 'spoc':
                mq = q == 0
            else:
                mq = (q & (1 | 2 | 4 | 8 | 16 | 32 | 128 | 512 | 1024 | 2048 | 4096)) == 0
            if x == 'qlp' and sec in BAD:
                cad = np.asarray(hd['CADENCENO'], float)
                try:
                    t = np.asarray(true_time(sec, cad, ra, dec), float)
                except Exception as e:
                    print('true_time fail', tic, sec, repr(e)[:100], flush=True)
                    continue
            good = mq & np.isfinite(t) & np.isfinite(y)
            if good.sum() < 100:
                continue
            np.savez(os.path.join(outd, f'{x}_{sec}.npz'), t=t[good], f=y[good].astype(float))
            return tic, sec, x
        except Exception as e:
            print('parse fail', tic, sec, x, repr(e)[:100], flush=True)
            continue
    return tic, sec, 'FAILED'

if __name__ == '__main__':
    jobs = []
    for tic in sys.argv[1:] or list(SEC):
        jobs += [(tic, s) for s in SEC[tic]]
    print('jobs', len(jobs), flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for i, res in enumerate(ex.map(one, jobs)):
            print(i, res, flush=True)
