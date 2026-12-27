import re
import requests

for name in ['lightcurves.py', 'apiclient.py', 'session.py', 'exposures.py']:
    u = f'https://raw.githubusercontent.com/pkgw/daschlab/main/daschlab/{name}'
    r = requests.get(u, timeout=60)
    print('===', name, r.status_code, len(r.text))
    if r.status_code == 200:
        open(f'teams/deepseek/cache/disc_ir/daschlab_{name}', 'w', encoding='utf-8').write(r.text)
        if name == 'lightcurves.py':
            i = r.text.find('apply_standard_rejections')
            print(r.text[i-500:i+4000])
