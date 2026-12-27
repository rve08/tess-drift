import requests,time
sql="SELECT column_name,description FROM tap_schema.columns WHERE table_name='gaiadr4.vari_eclipsing_binary'"
r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text)); print(r.text[:3000])
