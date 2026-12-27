import csv,os,time,requests,sys,concurrent.futures as cf
R={r['tic']:r['gaia_dr4'] for r in csv.DictReader(open('/home/claude/rv/le/long_eclipses.csv'))};os.makedirs('/home/claude/rv/we/ep',exist_ok=True)
J=[(R[t],k) for t in sys.argv[1:] for k in('EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_ASTROMETRY','EPOCH_PHOTOMETRY','EPOCH_PARAMETERS_RVS_DOUBLE')]
def dl(a):
    g,k=a;f=f'/home/claude/rv/we/ep/{g}_{k}.csv';e=''
    if os.path.exists(f) and os.path.getsize(f)>500: return g,k,'have'
    for i in range(5):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=g,RELEASE='Gaia DR4',RETRIEVAL_TYPE=k,FORMAT='csv'),timeout=200)
            if r.ok and r.content[:11]==b'solution_id': open(f,'wb').write(r.content);return g,k,len(r.content)
            e=str(r.status_code)+' '+r.text[:60].replace('\n',' ')
            if r.status_code in(204,400,404) or (r.ok and len(r.content)<300): return g,k,'none '+e
        except Exception as x: e=repr(x)[:60]
        time.sleep(4+4*i)
    return g,k,'FAILED '+e
with cf.ThreadPoolExecutor(2) as ex:
    for x in ex.map(dl,J): print(*x,flush=True)
print('END',flush=True)
