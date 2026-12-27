import requests
RA, DEC = 9.490717619498879, 60.373201233679865
url = 'https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query'
params = dict(catalog='fp_psc', spatial='cone', objstr=f'{RA} {DEC}', radius=40, outfmt=1)
r = requests.get(url, params=params, timeout=120)
print(r.status_code, len(r.text))
print(r.text[:3000])
open('teams/deepseek3/cache/irsa_twomass_gator.tbl', 'w').write(r.text)
