import requests
u = 'https://gea.esac.esa.int/tap-server/tap/sync'
for table in ['gaiadr4.vari_eclipsing_binary']:
    q = "SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='%s'" % table
    r = requests.get(u, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=q), timeout=120)
    print(r.status_code)
    j = r.json()
    print([m['name'] for m in j.get('metadata', [])])
    print([x[0] for x in j.get('data', [])])
