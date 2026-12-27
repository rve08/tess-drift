import requests
u='https://gea.esac.esa.int/data-server/data?ID=5404908173836312448&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV'
r=requests.get(u,timeout=60); open('teams/deepseek2/cache/darkdisc/epoch_135917659.csv','w').write(r.text); print(len(r.text.splitlines())); print('\n'.join(r.text.splitlines()[:3]));
