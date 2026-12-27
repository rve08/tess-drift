import requests
for cat in ['IV/39/tic82','IV/38/tic']:
 r=requests.get('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',params={'-source':cat,'-c':'38.45 53.53','-c.rs':'60','-out':'*'},timeout=30); print(cat,r.status_code,len(r.text),r.text[:500].replace('\n',' | '))
