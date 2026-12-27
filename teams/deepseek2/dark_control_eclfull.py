import requests,pandas as pd,io
sql="SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id=5404908173836312448"
for k in range(3):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60);
 if r.status_code==200: break
print(r.status_code,len(r.text)); d=pd.read_csv(io.StringIO(r.text)); print(d.T.to_string())
