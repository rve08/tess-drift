import requests
RA, DEC = 9.490717619498879, 60.373201233679865
q = f"""SELECT * FROM allwise_p3as_psd
 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {10/3600.0})) = 1"""
r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync', params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
print(r.status_code, len(r.text))
open('teams/deepseek3/cache/irsa_allwise_full.csv', 'w').write(r.text)
import pandas as pd, io
d = pd.read_csv(io.StringIO(r.text))
print(d.shape)
print(d.columns.tolist())
row = d.iloc[0]
for k in d.columns:
    print(k, '=', row[k])
