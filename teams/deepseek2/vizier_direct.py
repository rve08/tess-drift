import requests
base='https://vizier.cds.unistra.fr/viz-bin/asu-tsv'
for src in ['II/246/out','II/328/allwise']:
    try:
        r=requests.get(base,params={'-source':src,'-c':'287.828098 +42.457335','-c.rs':'5','-out.all':'1'},timeout=120)
        print('===',src,r.status_code,len(r.text)); print(r.text[:3500])
    except Exception as e: print('ERR',src,e)
