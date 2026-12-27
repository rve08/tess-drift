import requests,time
sql="SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit AS n JOIN gaiadr4.gaia_source AS s ON n.source_id=s.source_id WHERE n.inclination BETWEEN 80 AND 100 AND n.period BETWEEN 100 AND 2000 AND s.phot_g_mean_mag < 14.5"
for k in range(6):
 try:
  r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120); print(k,r.status_code,len(r.text),r.text[:1000]);
  if r.status_code==200: break
 except Exception as e: print('err',e)
 time.sleep(5)
