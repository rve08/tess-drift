import requests
sql="SELECT source_id,frequency,derived_primary_ecl_depth,derived_secondary_ecl_depth FROM gaiadr4.vari_eclipsing_binary WHERE source_id=5404908173836312448"
for k in range(4):
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=60); print(r.status_code,len(r.text),r.text[:800]);
 if r.status_code==200: break
