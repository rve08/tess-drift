import requests, time
T='https://gea.esac.esa.int/tap-server/tap/sync'
sql="SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.ap_xp' AND (column_name LIKE 'age_%' OR column_name LIKE 'radius_%' OR column_name LIKE 'lum_%' OR column_name LIKE 'mass_%' OR column_name LIKE 'teff_%' OR column_name LIKE 'youth%')"
for k in range(5):
    r=requests.post(T,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
    if r.status_code==200 and not r.text.lstrip().startswith('<'): break
    time.sleep(3+k*2)
print(r.status_code)
print(r.text[:8000])
