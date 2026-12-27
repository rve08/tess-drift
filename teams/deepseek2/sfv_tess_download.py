"""64-ds2-a best-15 follow-up: download one QLP TESS light curve for each of the 5 stars
that have MAST timeseries products (chosen sector covers a line-up). 5 requests."""
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
LC = OUT / 'sfv_tess'
LC.mkdir(exist_ok=True)
LOG = OUT / 'sfv_request_log.txt'
PICK = {167389970: (33, 'QLP'), 294001292: (12, 'QLP'), 130730352: (10, 'QLP'),
        189151409: (38, 'QLP'), 256366514: (54, 'QLP')}

for tic, (sec, prov) in PICK.items():
    try:
        d = pd.read_csv(OUT / f'sfv_tess_products_{tic}.csv')
    except Exception:
        d = pd.read_csv(OUT / f'sfv_tess_products_{tic}_cone.csv')
    d = d[(d.dataproduct_type == 'timeseries') & (d.target_name.astype(str) == str(tic))]
    q = d[(d.provenance_name == prov) & (d.sequence_number == sec)]
    if not len(q):
        print('missing product', tic, sec); continue
    r = q.iloc[0]
    uri = str(r.dataURL)
    fn = uri.split('/')[-1]
    dest = LC / str(tic) / fn
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 20000:
        print('exists', dest); continue
    url = 'https://mast.stsci.edu/api/v0.1/Download/file?uri=' + requests.utils.quote(uri, safe='')
    t0 = time.time()
    rq = requests.get(url, timeout=(30, 300))
    with open(LOG, 'a') as h:
        h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} TESSDL {tic} s{sec} status {rq.status_code} bytes {len(rq.content)}\n')
    print(tic, sec, rq.status_code, len(rq.content), round(time.time() - t0, 1), flush=True)
    if rq.status_code == 200 and len(rq.content) > 20000:
        dest.write_bytes(rq.content)
    time.sleep(0.5)
