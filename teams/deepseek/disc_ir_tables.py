import requests

for pat in ['p1bs', '4band', 'allsky']:
    q = ("SELECT table_name, description FROM tap_schema.tables "
         f"WHERE LOWER(table_name) LIKE '%{pat}%' OR LOWER(description) LIKE '%{pat}%'")
    r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync',
                     params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
    print('===', pat, r.status_code, len(r.text))
    print(r.text[:6000])
