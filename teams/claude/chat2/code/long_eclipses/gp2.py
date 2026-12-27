import json,os,time,requests,concurrent.futures as cf
os.makedirs('/home/claude/rv/le/gp',exist_ok=True);S=json.load(open('/home/claude/rv/le/sel.json'))
def dl(sid):
    f=f'/home/claude/rv/le/gp/{sid}.csv';e=''
    if os.path.exists(f) and os.path.getsize(f)>2000: return sid,'have'
    for k in range(5):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv'),timeout=200)
            if r.ok and b'g_flux' in r.content[:900]: open(f,'wb').write(r.content);return sid,len(r.content)
            e=str(r.status_code)
        except Exception as x: e=repr(x)[:60]
        time.sleep(4+4*k)
    return sid,'FAILED '+e
with cf.ThreadPoolExecutor(2) as ex:
    for x in ex.map(dl,S): print(x,flush=True)
print('END',flush=True)
