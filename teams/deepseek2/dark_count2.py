import requests,time
for sql in ["SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit WHERE inclination BETWEEN 80 AND 100 AND period BETWEEN 100 AND 2000"]:
 for k in range(4):
  try:
   r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=45); print(k,r.status_code,len(r.text),r.text[:250]);
   if r.status_code==200: break
  except Exception as e: print('err',e)
  time.sleep(3)
