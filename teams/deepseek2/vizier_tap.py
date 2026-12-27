import requests
T='https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'
def q(sql):
    r=requests.get(T,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=90); print(r.status_code,len(r.text)); return r.text
for sql in [
 "SELECT TOP 20 * FROM \"II/246/out\" WHERE 1=CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),CIRCLE('ICRS',287.828098,42.457335,0.003))",
 "SELECT TOP 20 * FROM \"II/328/allwise\" WHERE 1=CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),CIRCLE('ICRS',287.828098,42.457335,0.003))",
]:
    try: print(q(sql)[:2500])
    except Exception as e: print('ERR',e)
