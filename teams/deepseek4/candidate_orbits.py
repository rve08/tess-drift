import json, requests, pandas as pd
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
C = pd.read_csv('teams/deepseek4/edge_candidates.csv', dtype={'tic': str})
tics = sorted(set(C.tic.astype(str)))
ids = info[info.tic.isin(tics)]['gaia_dr4'].astype(str).str.replace(r'\.0$', '', regex=True).tolist()
q = ("SELECT n.*, v.frequency, v.frequency_error, v.derived_primary_ecl_depth, v.derived_secondary_ecl_depth, "
     "v.derived_primary_ecl_duration, v.derived_primary_ecl_phase, v.derived_secondary_ecl_phase, g.ra AS gra, g.dec AS gdec, g.phot_g_mean_mag "
     "FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary v ON n.source_id=v.source_id "
     "JOIN gaiadr4.gaia_source g ON n.source_id=g.source_id WHERE n.source_id IN (" + ','.join(ids) + ")")
import time
j = None
for attempt in range(6):
    r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=q), timeout=300)
    print('http', r.status_code, len(r.content), flush=True)
    if r.status_code == 200:
        try:
            j = r.json(); break
        except Exception as e:
            print('bad json', r.text[:200], flush=True)
    time.sleep(10 * (attempt + 1))
if j is None:
    raise SystemExit('Gaia query failed')
cols = [m['name'] for m in j['metadata']]
df = pd.DataFrame(j['data'], columns=cols)
df.to_csv('teams/deepseek4/candidate_orbits_raw.csv', index=False)
df['source_id'] = df['source_id'].astype(str)
# choose long-period row per source (outer orbit)
df['period'] = pd.to_numeric(df['period'])
long = df.sort_values('period', ascending=False).drop_duplicates('source_id')
long = long.merge(info[['tic', 'gaia_dr4']].assign(gaia_dr4=lambda x: x.gaia_dr4.astype(str).str.replace(r'\.0$', '', regex=True)), left_on='source_id', right_on='gaia_dr4', how='left')
long.to_csv('teams/deepseek4/candidate_orbits.csv', index=False)
print(long[['tic','source_id','solution_type','period','period_error','eccentricity','arg_periastron','t_periastron','inclination','inclination_error','frequency','derived_primary_ecl_depth','derived_secondary_ecl_depth','derived_primary_ecl_phase','derived_secondary_ecl_phase']].to_string(index=False))
