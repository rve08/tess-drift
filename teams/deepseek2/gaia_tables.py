import requests
url="https://gea.esac.esa.int/tap-server/tap/sync"
sql="SELECT table_name, description FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4%' AND (table_name LIKE '%nss%' OR table_name LIKE '%epoch%' OR table_name LIKE '%rvs%' OR table_name LIKE '%gaia_source%') ORDER BY table_name"
r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=120)
print(r.status_code,len(r.text)); print(r.text[:5000])
