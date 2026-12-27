import pickle,json,csv,os,time,requests,concurrent.futures as cf,sys
T=json.load(open('tic.json'));inv={str(v[0][0]):k for k,v in T.items() if v};os.makedirs('gp',exist_ok=True)
def dl(t):
    sid=inv[t];f=f'gp/{t}.csv'
    if os.path.exists(f) and os.path.getsize(f)>2000: return t,'have'
    e=''
    for k in range(5):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv'),timeout=200)
            if r.ok and b'g_flux' in r.content[:900]: open(f,'wb').write(r.content);return t,len(r.content)
            e=str(r.status_code)
        except Exception as x: e=repr(x)[:60]
        time.sleep(4+4*k)
    return t,'FAILED '+e
with cf.ThreadPoolExecutor(2) as ex:
    for x in ex.map(dl,sys.argv[1:]): print(x,flush=True)
