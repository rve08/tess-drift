import requests
for sql in ["SELECT table_name FROM tap_schema.tables WHERE table_name ILIKE '%tess%' OR table_name ILIKE '%tic%'", "SELECT column_name FROM tap_schema.columns WHERE table_name='gaiadr4.gaia_source' AND column_name ILIKE '%tic%'"]:
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text)); print(r.text[:2000])
