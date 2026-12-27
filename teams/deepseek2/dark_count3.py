import requests,time
sql="SELECT solution_type, COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit WHERE inclination BETWEEN 80 AND 100 AND period BETWEEN 100 AND 2000 GROUP BY solution_type"
for k in range(5):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(k,r.status_code,len(r.text),r.text[:1000]);
 if r.status_code==200: break
 time.sleep(4)
