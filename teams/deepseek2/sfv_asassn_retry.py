"""64-ds2-a ASAS-SN retry: finish as many of the 10 chosen stars as the remaining request
budget allows.  Hard cap: total logged requests <= 45 (including all earlier requests,
429s included: the log has 38 lines before this script)."""
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path('teams/deepseek2')
OUT = TEAM / 'cache' / 'triple_eclipses_gaia'
AS = OUT / 'sfv_asassn'
LOG = OUT / 'sfv_request_log.txt'
BASE = 'https://asassn-v3.ifa.hawaii.edu/v3'
S = requests.Session()
S.headers.update({'User-Agent': 'tess-drift-deepseek2/1.0 (research; anonymous)'})
top = pd.read_csv(OUT / 'sfv_best15.csv')
ORDER = [134357753, 253871023, 44048453, 167389970]


def nreq():
    return sum(1 for _ in open(LOG))


def one(url):
    global budget
    r = S.get(url, timeout=(20, 180))
    with open(LOG, 'a') as h:
        h.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} ASASSN {url[:140]} status {r.status_code} bytes {len(r.content)}\n')
    print('  ', r.status_code, len(r.content), url[:100], 'req#', nreq(), flush=True)
    return r


for tic in ORDER:
    if nreq() >= 45:
        print('budget exhausted'); break
    r0 = top[top.tic == tic].iloc[0]
    sid = str(int(r0.gaia_dr4))
    rf = AS / f'resolve_{sid}.json'
    lf = AS / f'lc_{sid}.csv'
    if not rf.exists():
        time.sleep(15)
        if nreq() >= 45: break
        r = one(f'{BASE}/resolve?q=DR4 {sid}')
        if r.status_code != 200:
            continue
        rf.write_text(r.text, encoding='utf-8')
    try:
        j = json.loads(rf.read_text()); cand = j.get('candidates') or []
        star_id = cand[0].get('star_id') if cand else None
    except Exception:
        star_id = None
    if star_id is None:
        print('no candidate', tic); continue
    print(tic, 'star_id', star_id)
    if not lf.exists() and nreq() < 45:
        time.sleep(15)
        if nreq() >= 45: break
        r = one(f'{BASE}/stars/{star_id}/lc?format=csv&cols=full')
        if r.status_code == 200 and len(r.content) > 500:
            lf.write_bytes(r.content)
            print('   saved lc', lf.stat().st_size)
print('total requests logged', nreq())
