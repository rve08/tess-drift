"""64-ds2-a best-15 follow-up: ASAS-SN v3 resolve + light curve for 10 stars (<=20 requests).
Chosen: the 6 best-15 stars without any TESS light curve, plus the top 4 TESS-covered ones."""
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
AS = OUT / 'sfv_asassn'
AS.mkdir(exist_ok=True)
LOG = OUT / 'sfv_request_log.txt'
BASE = 'https://asassn-v3.ifa.hawaii.edu/v3'
S = requests.Session()
S.headers.update({'User-Agent': 'tess-drift-deepseek2/1.0 (research; anonymous)'})
top = pd.read_csv(OUT / 'sfv_best15.csv')
NO_TESS = [377217925, 446519843, 276524768, 253871023, 44048453, 134357753]
TOP_TESS = [167389970, 301014606, 294001292, 289335451]
TICS = NO_TESS + TOP_TESS


def rq(url, **kw):
    """one request, no retry; log it."""
    try:
        r = S.get(url, timeout=(20, 180), **kw)
    except Exception as exc:  # noqa: BLE001
        with open(LOG, 'a') as h:
            h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} ASASSN ERR {url[:100]} {type(exc).__name__}\n')
        print('ERR', repr(exc)[:120], flush=True)
        return None
    with open(LOG, 'a') as h:
        h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} ASASSN {url[:140]} status {r.status_code} bytes {len(r.content)}\n')
    if r.status_code != 200:
        print('status', r.status_code, url[:90], flush=True)
        return None
    return r


for tic in TICS:
    r0 = top[top.tic == tic].iloc[0]
    sid = str(int(r0.gaia_dr4))
    rf = AS / f'resolve_{sid}.json'
    lf = AS / f'lc_{sid}.csv'
    if not rf.exists():
        q = rq(f'{BASE}/resolve', params={'q': f'DR4 {sid}'})
        if q is None:
            continue
        rf.write_text(q.text, encoding='utf-8')
    try:
        j = json.loads(rf.read_text())
        cand = j.get('candidates') or []
    except Exception as exc:  # noqa: BLE001
        print('json err', sid, exc); continue
    if not cand:
        print('no candidate', tic, sid, flush=True); continue
    star_id = cand[0].get('star_id')
    print(tic, sid, 'star_id', star_id, flush=True)
    if not lf.exists():
        q = rq(f'{BASE}/stars/{star_id}/lc', params={'format': 'csv', 'cols': 'full'})
        if q is None:
            continue
        lf.write_bytes(q.content)
    print('  lc bytes', lf.stat().st_size, flush=True)
    time.sleep(0.5)

n = sum(1 for _ in open(LOG))
print('request log lines now', n)
