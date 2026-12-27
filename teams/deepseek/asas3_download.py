"""ASAS-3 light curve for southern star A, as fixed in rule_old_plates.md."""
import os
import re
import time

import requests

OUT = 'teams/deepseek/cache/old_plates'
os.makedirs(OUT, exist_ok=True)
RA, DEC = 150.6917, -52.3028

u = 'https://www.astrouw.edu.pl/cgi-asas/asas_cat_input'
# The ASAS form expects RA in decimal HOURS (verified from its own help text), Dec in degrees.
data = dict(source='asas3', coo=f'{RA/15.0:.6f} {DEC}', equinox='2000', nmin='4', box='30', submit='Search')
for k in range(4):
    try:
        r = requests.post(u, data=data, timeout=120)
        print(r.status_code, len(r.text))
        break
    except Exception as e:
        print('ERR', repr(e)[:200]); time.sleep(3)
open(os.path.join(OUT, 'asas3_catalog.html'), 'w', encoding='utf-8').write(r.text)
print(r.text[:5000])
links = re.findall(r'href=["\']?(/cgi-asas/asas_variable/[^"\'>\s]+)', r.text)
print('LINKS:')
for l in links:
    print(l)
