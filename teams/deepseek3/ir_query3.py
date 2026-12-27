import requests
RA, DEC = 9.490717619498879, 60.373201233679865

q = "SELECT table_name FROM TAP_SCHEMA.tables WHERE lower(table_name) LIKE '%psc%' OR lower(table_name) LIKE '%2mass%' OR lower(table_name) LIKE '%wise%'"
r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
print(r.text[:4000])

q = f"""SELECT designation, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro,
 w3mpro, w3sigmpro, w4mpro, w4sigmpro
 FROM allwise_p3as_psd
 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {15/3600.0})) = 1"""
r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
print('=== WISE', r.status_code, len(r.text))
print(r.text[:3000])
open('teams/deepseek3/cache/irsa_allwise.csv', 'w').write(r.text)
