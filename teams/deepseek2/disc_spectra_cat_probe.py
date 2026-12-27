import requests
IRSA = 'https://irsa.ipac.caltech.edu/TAP/sync'
def q(sql, timeout=120):
    r = requests.get(IRSA, params={'QUERY': sql, 'FORMAT': 'csv'}, timeout=timeout)
    return r.status_code, r.text

for pat in ['%akari%', '%spitzer%', '%irac%', '%mips%', '%glimpse%', '%wise%', '%2mass%']:
    st, t = q("SELECT table_name, description FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '%s'" % pat)
    print('===', pat, st, len(t))
    for line in t.splitlines()[:25]:
        print(line[:200])
