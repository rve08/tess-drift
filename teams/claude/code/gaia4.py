import requests,time,sys,re
B='https://gea.esac.esa.int/tap-server/tap/async'
def q(sql,wait=240):
    for k in range(6):
        r=requests.post(B,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=sql),allow_redirects=False,timeout=60)
        if r.status_code in(302,303):break
        time.sleep(15)
    else:return 'submit failed %s'%r.status_code
    u=r.headers['Location'];t=time.time()
    while time.time()-t<wait:
        p=requests.get(u+'/phase',timeout=60).text.strip()
        if p in('COMPLETED','ERROR','ABORTED'):break
        time.sleep(5)
    if p!='COMPLETED':return p+' '+re.sub('<[^>]+>',' ',requests.get(u+'/error',timeout=60).text)[:300]
    return requests.get(u+'/results/result',timeout=120).text
if __name__=='__main__':print(q(sys.argv[1]))
