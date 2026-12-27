import requests

TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
def q(sql):
    r = requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'json', 'QUERY': sql}, timeout=240)
    r.raise_for_status()
    return r.json()

for tab in ['gaiadr4.ap_emission', 'gaiadr4.ap_xp', 'gaiadr4.ap_rvs', 'gaiadr4.ap_class',
            'gaiadr4.xp_summary', 'gaiadr4.vari_yso', 'gaiadr4.vari_summary']:
    print('===', tab, '===')
    j = q("SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='%s'" % tab)
    for c, d, u in j['data']:
        print(c, '|', (d or '')[:200], '|', u)

print('=== gaia_source columns matching xp/rv/spectral ===')
j = q("SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.gaia_source'")
for c, d, u in j['data']:
    if any(k in c.lower() for k in ['xp', 'rv', 'spectral', 'teff', 'lum', 'mass', 'radius', 'distance', 'activity', 'emission', 'ha_', 'halpha']):
        print(c, '|', (d or '')[:160], '|', u)

print('=== datalink links A ===')
for sid in [5404908173836312448, 427087807010098048]:
    u = 'https://gea.esac.esa.int/data-server/datalink/links?ID=Gaia+DR4+%d' % sid
    r = requests.get(u, timeout=120)
    print('---', sid, r.status_code, r.headers.get('content-type'))
    print(r.text[:6000])
