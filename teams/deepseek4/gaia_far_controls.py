import json, time, requests, pandas as pd
BASE = 'https://gea.esac.esa.int/tap-server/tap/sync'

def tap(adql, tries=5, timeout=240):
    last = None
    for k in range(tries):
        try:
            r = requests.get(BASE, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=adql), timeout=timeout)
            if r.status_code != 200:
                print('HTTP', r.status_code, r.text[:300], flush=True)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last = e
            print('retry', k, repr(e)[:200], flush=True)
            time.sleep(5 * (k + 1))
    raise RuntimeError(last)

j = json.load(open('teams/claude/chat2/data/third_star_windows.json'))
far = j['FAR']
far_ids = sorted(far.keys())
# deterministic pick of 100 FAR stars, spread over the sorted list (same brightness range as EDGE by construction)
pick = [far_ids[int(round(i * (len(far_ids) - 1) / 99))] for i in range(100)]
missing = {'270848701': '5329503318496519680', '358795247': '4538147214732828032', '14839347': '2058085351143518464',
           '42565581': '3116700197246549632', '321978218': '4973506334166805376'}
out = {sid: {'group': 'FAR', 'tic_windows': far[sid].get('tic')} for sid in pick}
for t, sid in missing.items():
    out[sid] = {'group': 'control_missing', 'tic_windows': t}
ids = ','.join(out)
q = ("SELECT n.source_id, n.solution_type, n.period, n.period_error, n.inclination, n.inclination_error, "
     "n.eccentricity, n.arg_periastron, n.t_periastron, n.significance, v.frequency, g.ra, g.dec, g.phot_g_mean_mag "
     "FROM gaiadr4.nss_two_body_orbit AS n JOIN gaiadr4.vari_eclipsing_binary AS v ON n.source_id=v.source_id "
     "JOIN gaiadr4.gaia_source AS g ON n.source_id=g.source_id "
     f"WHERE n.source_id IN ({ids})")
resp = tap(q)
cols = [m['name'] for m in resp['metadata']]
rows = [dict(zip(cols, r)) for r in resp['data']]
print('rows', len(rows), 'of', len(out))
for r in rows:
    r.update(out[str(r['source_id'])])
df = pd.DataFrame(rows)
df.to_csv('teams/deepseek4/gaia_far_controls.csv', index=False)
print(df.head().to_string())
print(df['group'].value_counts().to_string())
print('matched', df['source_id'].nunique())
print('\nTICs from windows:', df[df.group == 'FAR'].tic_windows.head().tolist())
missing_ids = [sid for sid in out if str(sid) not in set(df.source_id.astype(str))]
print('unmatched ids', missing_ids)
