from audit_fetch import *
import zipfile,io
check={99:'459333241',100:'329089161',101:'250119205',102:'308731030',103:'216088118',104:'265613590'}
extras={'445629492':[18,58,85],'165310952':[14,16,54,55,56,74,75,76,81,82,83],'155168028':[83],'265613590':[102,103,104],'278352276':[15],'273919067':[15,83],'102929927':[14],'309025182':[100],'250119205':[102],'329089161':[101],'244685313':[14],'216088118':[12,39,66,103]}
def cut(s):
    t=check[s]
    f=files[t,s,'qlp']
    to=l.g.root/f'cut{s}.fits'
    if to.exists():return
    hd=d.fits.getheader(f)
    for sz in [5,7,9]:
        try:
            a=d.requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=hd['RA_OBJ'],dec=hd['DEC_OBJ'],y=sz,x=sz,units='px',sector=s),timeout=100)
            a.raise_for_status()
            z=zipfile.ZipFile(io.BytesIO(a.content))
            to.write_bytes(z.read(next(u for u in z.namelist() if u.endswith('.fits'))))
            return
        except Exception as e:print(s,str(e)[:130],flush=True)
if __name__=='__main__':
    items,files=load()
    jobs=[(t,s,'qlp') for s,t in check.items()]+[(t,s,'qlp') for t,ss in extras.items() for s in ss]+[('244685313',14,'ffi')]
    jobs={k:items[k] for k in jobs if k in items and not files[k].exists()}
    with d.ThreadPoolExecutor(5) as pool:
        list(pool.map(l.g.task,jobs.items()))
        print('missing',[k for k in jobs if not files[k].exists()],flush=True)
        list(pool.map(cut,check))
