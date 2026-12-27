import requests, sys

TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'

def q(sql):
    r = requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'json', 'QUERY': sql}, timeout=240)
    r.raise_for_status()
    return r.json()

print('=== gaiadr4 tables ===')
j = q("SELECT table_name, description FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4%'")
for row in j['data']:
    print(row[0], '|', (row[1] or '')[:110])

print('=== astrophysical_parameters columns ===')
j = q("SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.astrophysical_parameters'")
for c, d, u in j['data']:
    print(c, '|', (d or '')[:170], '|', u)
