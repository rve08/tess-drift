import requests, sys, json, time

BASE = 'https://gea.esac.esa.int/tap-server/tap/sync'

def tap(adql, fmt='json', tries=4, timeout=180):
    last = None
    for k in range(tries):
        try:
            r = requests.get(BASE, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT=fmt,
                                               QUERY=adql, PHASE='RUN'), timeout=timeout)
            if r.status_code != 200:
                print('HTTP', r.status_code, r.text[:500])
            r.raise_for_status()
            return r
        except Exception as e:
            last = e
            print('retry', k, repr(e)[:200], flush=True)
            time.sleep(3 * (k + 1))
    raise RuntimeError(last)

if __name__ == '__main__':
    sid = '427087807010098048'
    q = ("SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id = %s" % sid)
    r = tap(q, fmt='json')
    j = r.json()
    print('cols', j.get('metadata', [])[:0])
    print('n', len(j.get('data', [])))
    if j.get('data'):
        cols = [m['name'] for m in j['metadata']]
        row = dict(zip(cols, j['data'][0]))
        for k in cols:
            print(k, '=', row[k])
        json.dump(row, open('teams/deepseek3/cache/gaia_nss_row.json', 'w'), default=str, indent=1)
