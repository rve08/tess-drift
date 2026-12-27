import os, io, requests, pandas as pd

TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
OUT = 'cache/disc_spectra/gaia'
os.makedirs(OUT, exist_ok=True)
IDS = [5404908173836312448, 427087807010098048]
idlist = ','.join(str(i) for i in IDS)

def fetch(sql, name):
    r = requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': sql}, timeout=240)
    if r.status_code != 200 or r.text.startswith('<'):
        print('FAILED', name, r.status_code, r.text[:300])
        return None
    df = pd.read_csv(io.StringIO(r.text))
    df.to_csv(os.path.join(OUT, name), index=False)
    print(name, df.shape, 'cols:', list(df.columns)[:12])
    return df

tables = ['gaia_source', 'ap_xp', 'ap_xp_supp', 'ap_emission', 'ap_rvs', 'ap_class', 'ap_class_ir',
          'xp_summary', 'vari_yso', 'vari_eclipsing_binary', 'vari_summary', 'vari_rad_vel_statistics',
          'astrometric_supplement', 'nss_two_body_orbit', 'nss_acceleration_astro', 'nss_non_linear_spectro',
          'vari_long_period_variable', 'vari_rotation_modulation', 'vari_pms_oscillator', 'vari_flaring_star',
          'vari_short_timescale']
for t in tables:
    try:
        sql = 'SELECT * FROM gaiadr4.%s WHERE source_id IN (%s)' % (t, idlist)
        fetch(sql, t + '.csv')
    except Exception as e:
        print('ERR', t, repr(e))

print('=== tables matching cluster/member ===')
r = requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
    'QUERY': "SELECT table_name, description FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4%' AND (table_name LIKE '%cluster%' OR table_name LIKE '%member%')"}, timeout=240)
print(r.text[:4000])

print('=== datalink links ===')
for sid in IDS:
    for suffix in ['', '&RETRIEVAL_TYPE=XP_CONTINUOUS']:
        u = 'https://gea.esac.esa.int/data-server/datalink/links?ID=Gaia+DR4+%d%s' % (sid, suffix)
        try:
            rr = requests.get(u, timeout=60)
            print('---', sid, suffix, rr.status_code, rr.headers.get('content-type'))
            print(rr.text[:2500])
        except Exception as e:
            print('ERR', sid, suffix, repr(e))
