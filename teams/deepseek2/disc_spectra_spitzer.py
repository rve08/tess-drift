import requests
IRSA='https://irsa.ipac.caltech.edu/TAP/sync'
for name,(ra,dec) in {'A':(150.6916509141691,-52.30277619958889),'B':(9.490717619498879,60.373201233679865)}.items():
    for cat,rad in [('mipsgalc',0.003),('mipsgalc',0.008),('glimpse360c',0.003),('glimpsepropc',0.003)]:
        sql="SELECT * FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.8f,%.8f,%.6f))=1"%(cat,ra,dec,rad)
        try:
            r=requests.get(IRSA,params={'QUERY':sql,'FORMAT':'csv'},timeout=90)
            print(name,cat,rad,r.status_code,len(r.text),r.text[:200].replace('\n',' '))
        except Exception as e: print(name,cat,rad,'ERR',repr(e)[:120])
