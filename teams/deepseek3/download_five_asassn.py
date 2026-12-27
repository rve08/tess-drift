import os, sys, json, time, requests

ROOT = 'teams/deepseek3'
CACHE = os.path.join(ROOT, 'cache', 'five_laps')
COORD = {}
for line in open(os.path.join(ROOT, 'five_stars_coords.csv')).read().splitlines()[1:]:
    if line.strip():
        a = line.split(',')
        COORD[a[-1]] = (float(a[1]), float(a[2]))

def get(url, params, n=4, timeout=120):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code == 200:
                return r
        except Exception as e:
            pass
        time.sleep(2 + 3 * i)
    return None

for tic in sys.argv[1:] or list(COORD):
    ra, dec = COORD[tic]
    outd = os.path.join(CACHE, tic); os.makedirs(outd, exist_ok=True)
    jp = os.path.join(outd, 'asassn_cone.json')
    if not os.path.exists(jp):
        r = get('https://asassn-v3.ifa.hawaii.edu/v3/stars/cone', dict(ra=ra, dec=dec, r=30), timeout=90)
        if r is None:
            print(tic, 'cone FAILED'); continue
        open(jp, 'wb').write(r.content)
    j = json.load(open(jp))
    rows = j.get('rows', [])
    print(tic, 'cone rows', len(rows), [(x['star_id'], round(float(x.get('sep_arcsec', 999)), 2), x.get('mag')) for x in rows[:6]])
    if not rows:
        continue
    best = min(rows, key=lambda x: float(x.get('sep_arcsec', 999)))
    sid = int(best['star_id'])
    lp = os.path.join(outd, 'asassn_lc.csv')
    if not os.path.exists(lp) or os.path.getsize(lp) < 1000:
        r = get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc', dict(format='csv'), timeout=180)
        if r is not None:
            open(lp, 'wb').write(r.content)
            print(tic, 'saved', len(r.content), 'star', sid)
        else:
            print(tic, 'LC FAILED')
    else:
        print(tic, 'LC exists')
