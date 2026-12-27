"""ESA archive with asynchronous jobs: one at a time, waits when the server is busy"""
import urllib.request,urllib.parse,csv,io,time,re
U='https://gea.esac.esa.int/tap-server/tap/async'
def atap(q,maxwait=900):
    d=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,PHASE='RUN')).encode();t0=time.time();loc=None
    while time.time()-t0<maxwait and not loc:
        try:r=urllib.request.urlopen(urllib.request.Request(U,data=d),timeout=60);loc=r.geturl()
        except Exception as x:time.sleep(20)
    if not loc or loc.rstrip('/')==U:return None
    while time.time()-t0<maxwait:
        try:p=urllib.request.urlopen(loc+'/phase',timeout=60).read().decode().strip()
        except Exception:time.sleep(10);continue
        if p=='COMPLETED':
            for _ in range(5):
                try:return list(csv.DictReader(io.StringIO(urllib.request.urlopen(loc+'/results/result',timeout=170).read().decode())))
                except Exception:time.sleep(10)
        if p in('ERROR','ABORTED'):
            print('job',p,re.sub(r'<[^>]+>',' ',urllib.request.urlopen(loc+'/error',timeout=60).read().decode())[-400:]);return None
        time.sleep(6)
    return None
