import requests,time,io,pandas as pd
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
sid=1655316649698547456
sql=f"SELECT source_id,solution_type,period,period_error,eccentricity,eccentricity_error,arg_periastron,arg_periastron_error,t_periastron,t_periastron_error,inclination,significance,gof FROM gaiadr4.nss_two_body_orbit WHERE source_id={sid}"
for k in range(5):
 r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=300)
 print(k,r.status_code,len(r.text),r.text[:100].encode("ascii","replace").decode())
 if r.status_code==200 and r.text.startswith("source_id"): print(r.text[:1200]); break
 time.sleep(8)
