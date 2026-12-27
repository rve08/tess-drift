import requests

q = "SELECT column_name,unit,description FROM TAP_SCHEMA.columns WHERE table_name='nss_two_body_orbit'"
r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync',
                 params={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'json', 'QUERY': q}, timeout=120)
print(r.status_code)
j = r.json()
print(len(j.get('data', [])))
for row in j.get('data', []):
    print(row[0], '|', row[1], '|', str(row[2])[:100])
