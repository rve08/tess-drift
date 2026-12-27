import requests
for sql in ["SELECT column_name FROM tap_schema.columns WHERE table_name='gaiadr4.gaia_source' AND (column_name LIKE 'phot_variable%' OR column_name LIKE 'vari%')","SELECT column_name FROM tap_schema.columns WHERE table_name='gaiadr4.vari_summary'"]:
 for k in range(5):
  r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(k,r.status_code,len(r.text),r.text[:1500]);
  if r.status_code==200: break
