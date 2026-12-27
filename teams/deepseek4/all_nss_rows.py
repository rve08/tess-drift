import sys, requests, pandas as pd, time
# query all nss rows + vari info for one source id / tic from unsearched table
info = pd.read_csv('teams/deepseek4/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
tic = sys.argv[1]
sid = info[info.tic == tic]['gaia_dr4'].astype(str).str.replace(r'\.0$', '', regex=True).iloc[0]
q = ("SELECT n.*, v.frequency, v.derived_primary_ecl_depth, v.derived_secondary_ecl_depth, "
     "v.derived_primary_ecl_phase, v.derived_secondary_ecl_phase FROM gaiadr4.nss_two_body_orbit n "
     "JOIN gaiadr4.vari_eclipsing_binary v ON n.source_id=v.source_id WHERE n.source_id=" + sid)
for k in range(5):
    r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=q), timeout=300)
    print('http', r.status_code, len(r.content))
    if r.status_code == 200:
        j = r.json(); cols = [m['name'] for m in j['metadata']]; df = pd.DataFrame(j['data'], columns=cols)
        print(df[['solution_type','subtype','bit_index','period','period_error','eccentricity','arg_periastron','t_periastron','inclination','inclination_error','significance','bic','gof','frequency','derived_primary_ecl_depth','derived_secondary_ecl_depth','derived_primary_ecl_phase','derived_secondary_ecl_phase']].to_string(index=False))
        df.to_csv('teams/deepseek4/all_nss_' + tic + '.csv', index=False)
        break
    time.sleep(8)
