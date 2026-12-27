import requests
try:
 r=requests.get('https://api.semanticscholar.org/graph/v1/paper/search',params={'query':'V498 Cygni OR TIC 13968858','limit':20,'fields':'title,year,externalIds,abstract'},timeout=60)
 print(r.status_code,len(r.text)); print(r.text[:2500])
except Exception as e: print('S2 ERR',e)
try:
 r=requests.get('https://simbad.cds.unistra.fr/simbad/sim-tap/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':"SELECT main_id,id,otype,ra,dec FROM basic WHERE main_id='V* V498 Cyg'"},timeout=60)
 print('simbad',r.status_code,len(r.text),r.text[:500])
except Exception as e: print('SIMBAD ERR',e)
