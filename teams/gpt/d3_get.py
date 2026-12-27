from audit_fetch import load,d,l
import r3_tap as tap
import requests,zipfile,io
sid={'265613590':'6509024934249557376','55253556':'5546912746259067264','244685313':'2029046561868052992'}
R=d.base/'cache'/'dark3'
R.mkdir(exist_ok=True)
tap.folder=R
stars={t:next(r for r in d.read('../claude/shared/gaia_pairs_with_third_body.csv') if r['gaia_dr4']==s) for t,s in sid.items()}
def query(k):
    if (R/(k+'.csv')).exists():return
    if k=='rv':
        r=requests.get('https://gea.esac.esa.int/data-server/data?ID='+','.join(sid.values()),params=dict(RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PARAMETERS_RVS_SINGLE',FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=135)
        r.raise_for_status()
        z=zipfile.ZipFile(io.BytesIO(r.content))
        (R/'rvs.zip').write_bytes(r.content)
        for t,s in sid.items():
            n=next((x for x in z.namelist() if s in x),None)
            if n:(R/(t+'_rv.csv')).write_bytes(z.read(n))
            print('RV',t,n,flush=True)
        return
    tap.tap('SELECT * FROM gaiadr4.'+k+' WHERE source_id IN ('+','.join(sid.values())+')',k,True)
def work(k):
    for _ in range(3):
        try:return query(k)
        except Exception as e:print(k,str(e)[:230],flush=True)
def sectors(items):
    for t in sid:
        for s in sorted({s for u,s,k in items if t==u}):
            k=next(k for k in ['spoc','ffi','qlp'] if (t,s,k) in items)
            yield t,s,k
if __name__=='__main__':
    items,b=load()
    jobs={k:items[k] for k in sectors(items) if not b[k].exists()}
    with d.ThreadPoolExecutor(2) as esa,d.ThreadPoolExecutor(5) as mast:
        tasks=list(esa.submit(work,x) for x in ['nss_two_body_orbit','rv','gaia_source'])
        list(mast.map(l.g.task,jobs.items()))
        print('missing',[k for k in jobs if not b[k].exists()],flush=True)
