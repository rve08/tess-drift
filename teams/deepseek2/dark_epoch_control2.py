import requests,pandas as pd,numpy as np
for sid in ['5404908173836312448']:
 u=f'https://gea.esac.esa.int/data-server/data?ID=Gaia+DR4+{sid}&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV'
 r=requests.get(u,timeout=120); print(r.status_code,len(r.text),len(r.text.splitlines())); open('teams/deepseek2/cache/darkdisc/epoch_full_135917659.csv','w').write(r.text); print(r.text[:500])
