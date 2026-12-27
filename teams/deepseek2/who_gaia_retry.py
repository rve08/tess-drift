import pandas as pd, requests, time, json, os
out='teams/deepseek2/cache/who_is_right/gaia/'
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str); ids=sorted(set(d.gaia_dr4.dropna().str.strip()))
missing=[]
for i in range(0,len(ids),25):
    f=out+f'nss_{i:03d}.json'
    if not os.path.exists(f): missing+=ids[i:i+25]
print('missing',len(missing),flush=True)
cols=('source_id, solution_type, original_solution_types, subtype, gof, significance, efficiency, bic, flags, '
      'parallax, parallax_error, period, period_error, t_periastron, t_periastron_error, eccentricity, eccentricity_error, '
      'inclination, inclination_error, arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, '
      'semi_major_axis, semi_major_axis_error, a_thiele_innes, a_thiele_innes_error, b_thiele_innes, b_thiele_innes_error, '
      'f_thiele_innes, f_thiele_innes_error, g_thiele_innes, g_thiele_innes_error, astrometric_jitter, ref_flux_g, '
      'rv_used, rv_used_in_astrometry, rv_n_obs_primary, rv_n_good_obs_primary, rv_n_obs_secondary, rv_n_good_obs_secondary')
url='https://gea.esac.esa.int/tap-server/tap/sync'
rows=[]; meta=None
for bi in range(0,len(missing),10):
    batch=missing[bi:bi+10]
    q=f"SELECT {cols} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(batch)})"
    for a in range(12):
        try:
            r=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'json','QUERY':q},timeout=180)
            if r.status_code==200 and r.text.lstrip().startswith('{'):
                j=r.json(); meta=meta or [m['name'] for m in j['metadata']]; rows+=j.get('data',[]); print('ok',bi,len(j.get('data',[])),flush=True); break
            print('status',bi,r.status_code,flush=True)
        except Exception as e: print('err',bi,repr(e)[:80],flush=True)
        time.sleep(3)
    else: print('FAILED',bi,flush=True)
pd.DataFrame(rows,columns=meta).to_csv(out+'nss_missing_retry.csv',index=False)
print('rows',len(rows),flush=True)
