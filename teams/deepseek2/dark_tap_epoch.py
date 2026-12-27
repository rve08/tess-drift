import requests
sql="SELECT table_name FROM tap_schema.tables WHERE LOWER(table_name) LIKE '%epoch%' OR LOWER(table_name) LIKE '%photometry%'"
for i in range(4):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text),r.text[:2000]);
 if r.status_code==200: break
