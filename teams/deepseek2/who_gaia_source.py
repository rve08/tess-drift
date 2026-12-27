import pandas as pd, requests, time, json
from pathlib import Path
out=Path('teams/deepseek2/cache/who_is_right/gaia')
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str)
d=d[d.gaia_dr4.notna()].copy()
has=pd.to_numeric(d.gaia_outer_d,errors='coerce').notna()
ids=sorted(set(d.loc[has,'gaia_dr4'].str.strip()))
print('ids',len(ids),flush=True)
cols='source_id, ref_epoch, ra, dec, parallax, parallax_error, parallax_over_error, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, astrometric_excess_noise, phot_variable_flag'
url='https://gea.esac.esa.int/tap-server/tap/sync'
for bi in range(0,len(ids),30):
    batch=ids[bi:bi+30]; f=out/f'src_{bi:03d}.json'
    if f.exists() and f.stat().st_size>1000:
        try:
            j=json.loads(f.read_text());
            if 'data' in j: print('cached',bi,len(j['data']),flush=True); continue
        except Exception: pass
    q=f"SELECT {cols} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(batch)})"
    for a in range(10):
        try:
            r=requests.get(url,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'json','QUERY':q},timeout=180)
            if r.status_code==200 and r.text.lstrip().startswith('{'):
                f.write_text(r.text); j=r.json(); print('batch',bi,len(j.get('data',[])),flush=True); break
            print('batch',bi,'status',r.status_code,flush=True)
        except Exception as e: print('batch',bi,'err',repr(e)[:80],flush=True)
        time.sleep(4)
    else: print('FAILED',bi,flush=True)
print('done',flush=True)
