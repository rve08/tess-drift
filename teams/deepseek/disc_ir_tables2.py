import requests

q = "SELECT table_name, description FROM tap_schema.tables WHERE LOWER(table_name) LIKE '%twomass%' OR LOWER(table_name) LIKE '%2mass%'"
r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
print(r.status_code)
print(r.text[:3000])
