import requests
for name,url,sql in [
 ('twomass','https://irsa.ipac.caltech.edu/TAP/sync', "SELECT * FROM twomass_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',287.828098,42.457335,0.01))=1"),
 ('wise','https://irsa.ipac.caltech.edu/TAP/sync', "SELECT * FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',287.828098,42.457335,0.01))=1"),
]:
    try:
        r=requests.get(url,params={'QUERY':sql,'FORMAT':'csv'},timeout=180); print('===',name,r.status_code,len(r.text)); print(r.text[:3000])
    except Exception as e: print('ERR',name,e)
