import requests
for tic,sid in [('249892331',452517621170612352),('143603179',6662483011927900928)]:
 sql=f"SELECT source_id,frequency,derived_primary_ecl_phase,derived_secondary_ecl_phase,derived_primary_ecl_depth,derived_secondary_ecl_depth,derived_primary_ecl_duration,derived_secondary_ecl_duration FROM gaiadr4.vari_eclipsing_binary WHERE source_id={sid}"
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120); print(tic,r.status_code,len(r.text)); print(r.text[:2000])
