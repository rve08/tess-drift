import pandas as pd, numpy as np, requests, time, json
from pathlib import Path
out=Path('teams/deepseek2/cache/who_is_right/gaia'); out.mkdir(parents=True,exist_ok=True)
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str)
for c in ['lap_d','lap_err_d','gaia_outer_d','gaia_outer_err_d','dr3_outer_d','stretch','inner_period_d','baseline_d','n_laps','g_mag','sep_arcsec']:
    d[c]=pd.to_numeric(d[c],errors='coerce')
d['gaia_dr4']=d['gaia_dr4'].fillna('').str.strip()
d=d[d.gaia_dr4!='']
ids=sorted(set(d.gaia_dr4))
print('unique gaia ids',len(ids),flush=True)
cols=('source_id, solution_type, original_solution_types, subtype, gof, significance, efficiency, bic, flags, '
      'parallax, parallax_error, period, period_error, t_periastron, t_periastron_error, eccentricity, eccentricity_error, '
      'inclination, inclination_error, arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, '
      'semi_major_axis, semi_major_axis_error, a_thiele_innes, a_thiele_innes_error, b_thiele_innes, b_thiele_innes_error, '
      'f_thiele_innes, f_thiele_innes_error, g_thiele_innes, g_thiele_innes_error, astrometric_jitter, ref_flux_g, '
      'rv_used, rv_used_in_astrometry, rv_n_obs_primary, rv_n_good_obs_primary, rv_n_obs_secondary, rv_n_good_obs_secondary')
url='https://gea.esac.esa.int/tap-server/tap/sync'
for bi in range(0,len(ids),25):
    batch=ids[bi:bi+25]
    f=out/f'nss_{bi:03d}.json'
    if f.exists() and f.stat().st_size>2000:
        try:
            j=json.loads(f.read_text())
            if 'data' in j: print('cached',bi,len(j['data']),flush=True); continue
        except Exception: pass
    q=f"SELECT {cols} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(batch)})"
    for attempt in range(10):
        try:
            r=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'json','QUERY':q},timeout=180)
            if r.status_code==200 and r.text.lstrip().startswith('{'):
                f.write_text(r.text); j=r.json(); print('batch',bi,len(j.get('data',[])),flush=True); break
            print('batch',bi,'status',r.status_code,r.text[:100].replace('\n',' '),flush=True)
        except Exception as e: print('batch',bi,'err',repr(e)[:100],flush=True)
        time.sleep(4)
    else:
        print('FAILED batch',bi,flush=True)
print('done',flush=True)
