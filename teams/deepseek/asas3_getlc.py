"""Download the ASAS-3 light curve of the target A (nearest ID 100246-5218.1)."""
import os
import time

import requests

OUT = 'teams/deepseek/cache/old_plates'
ASAS_ID = '100246-5218.1'
u = f'http://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?{ASAS_ID},asas3'
for k in range(5):
    try:
        r = requests.post(u, data=dict(desig=ASAS_ID, GetData='GetData'), timeout=300)
        print(r.status_code, len(r.content))
        if r.status_code == 200:
            open(os.path.join(OUT, 'asas3_A_lightcurve.txt'), 'wb').write(r.content)
            break
    except Exception as e:
        print('ERR', repr(e)[:200]); time.sleep(4)
t = open(os.path.join(OUT, 'asas3_A_lightcurve.txt'), encoding='utf-8', errors='replace').read()
print(t[:8000])
