
import requests,time,re,csv,io
B='https://gea.esac.esa.int/tap-server/tap/async'
def atap(q,wait=1800):
    s=requests.Session();u=None
    for k in range(60):
        try:
            r=s.post(B,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=q),timeout=60,allow_redirects=False)
            if r.status_code in(302,303): u=r.headers['Location'];break
            err=r.status_code
        except Exception as e: err=repr(e)[:80]
        time.sleep(8)
    if not u: return 'no job '+str(err)
    print('job',u.split('/')[-1],flush=True);t=time.time();p=''
    while time.time()-t<wait:
        time.sleep(10)
        try: p=s.get(u+'/phase',timeout=40).text.strip()
        except Exception: continue
        if p in('COMPLETED','ERROR','ABORTED'): break
    if p!='COMPLETED': return p+' '+(s.get(u+'/error',timeout=60).text[-600:] if p=='ERROR' else '')
    for k in range(60):
        try:
            r=s.get(u+'/results/result',timeout=300)
            if r.ok and '<html' not in r.text[:80].lower(): return list(csv.DictReader(io.StringIO(r.text)))
        except Exception: pass
        time.sleep(8)
    return 'no result'
