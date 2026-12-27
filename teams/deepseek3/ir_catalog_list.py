import requests
urls = [
 'https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-scan?mode=ascii',
 'https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-scan?mode=ascii&submit=SelectCatalogue',
 'https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?catalog=twomass_psc&spatial=cone&ra=9.49&dec=60.37&radius=10&outfmt=1',
]
for u in urls:
    try:
        r = requests.get(u, timeout=90)
        print('===', u[:100], r.status_code, len(r.text))
        print(r.text[:500].replace('\n', ' | '))
    except Exception as e:
        print('ERR', repr(e)[:200])

# search TAP_SCHEMA for any table having a column named j_m or jmag
q = "SELECT table_name, column_name FROM TAP_SCHEMA.columns WHERE lower(column_name) IN ('j_m','h_m','k_m','kmag','jmag','hmag')"
r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
print('=== TAP col search', r.status_code, len(r.text))
print(r.text[:3000])
