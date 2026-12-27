import requests
from urllib.parse import quote

RA, DEC = 9.490717619498879, 60.373201233679865

# 1. discover IRSA tables
for pat in ['%twomass%', '%wise%']:
    q = f"SELECT table_name, description FROM TAP_SCHEMA.tables WHERE lower(table_name) LIKE '{pat}'"
    r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
    print('===', pat, r.status_code)
    print(r.text[:2500])

# 2. VizieR TAP for 2MASS and ALLWISE
base = 'https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'
for tbl, cols in [('"II/246/out"', '*'), ('"II/328/allwise"', '*')]:
    q = f"""SELECT {cols} FROM {tbl}
    WHERE 1 = CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), CIRCLE('ICRS', {RA}, {DEC}, 0.006))"""
    try:
        r = requests.get(base, params=dict(request='doQuery', lang='ADQL', format='csv', query=q), timeout=120)
        print('===', tbl, r.status_code, len(r.text))
        print(r.text[:2000])
        open('teams/deepseek3/cache/vizier_' + ('2mass' if '246' in tbl else 'allwise') + '.csv', 'w').write(r.text)
    except Exception as e:
        print(tbl, 'ERR', repr(e)[:300])
