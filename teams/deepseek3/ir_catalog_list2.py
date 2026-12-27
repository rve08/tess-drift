import requests, re
r = requests.get('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-scan?mode=ascii', timeout=180)
open('teams/deepseek3/cache/gator_catalogs.txt', 'w', encoding='utf8', errors='replace').write(r.text)
lines = r.text.splitlines()
print('lines', len(lines))
for i, l in enumerate(lines):
    if '2mass' in l.lower() or '2 mass' in l.lower() or 'twomass' in l.lower():
        print(i, repr(l[:300]))
