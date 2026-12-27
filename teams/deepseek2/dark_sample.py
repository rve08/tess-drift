import requests
sql="SELECT TOP 1 source_id,period,inclination,ref_flux_g,phot_g_n_obs,phot_g_n_good_obs FROM gaiadr4.nss_two_body_orbit WHERE solution_type='Orbital' AND inclination BETWEEN 80 AND 100 AND period BETWEEN 100 AND 2000"
for i in range(4):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text),r.text[:1000]);
 if r.status_code==200: break
