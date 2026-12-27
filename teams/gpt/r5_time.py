"""Parametric, exposure-integrated sector fits. Timing search uses only original linear ephemerides."""
from r5_get import *
from measure import mad
from scipy.optimize import least_squares
from r5_predict import predict
paths=index()
def light(key,flux='auto'):
    with fits.open(paths[key]) as h:
        d=h[1].data
        col=next(c for c in ('PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX') if c in d.names) if flux=='auto' else flux
        t=d['TIME'].astype(float); f=d[col].astype(float)
        j=(d['QUALITY']==0)&np.isfinite(t+f)
        cad=round(np.nanmedian(np.diff(t))*86400)
        return t[j],f[j]/np.median(f[j]),cad,col
def sector(tic,t,y,cad,k,deg=2,win=3.6):
    d=diag[tic];p=float(d['period']);w=float(d[k+'_hwhm'])*p
    ep=float(d[k]);expo=float(d[k+'_exponent'])
    n=np.rint((t-ep)/p)
    x=(t-ep-n*p)/w
    use=abs(x)<win
    x=x[use];n=n[use];f=y[use]-1
    # Sub-sample individual exposures. Fit a new eclipse width and exponent.
    grid=x[:,None]+(np.arange(9)-4)*cad/(9*86400*w)
    X=np.column_stack([x**i for i in range(deg+1)])
    depth=max(.001,np.percentile(f,80)-np.percentile(f,5))
    def fun(z):
        shape=np.exp(-np.log(2)*abs((grid-z[0])/z[1])**z[2]).mean(1)
        return X@z[4:]-z[3]*shape-f
    sig=max(.00005,mad(np.diff(f))/np.sqrt(2))
    opt=least_squares(fun,[0,1,expo,depth,np.median(f),*([0.]*deg)],bounds=([-.95,.6,1.3,0,*([-1.]*(deg+1))],[.95,1.5,9.,1,*([1.]*(deg+1))]),loss='soft_l1',f_scale=sig*1.6,x_scale='jac')
    assert opt.success and abs(opt.x[0])<.94 and opt.x[3]>0
    # Clustered sandwich for robust least squares, by whole eclipse.
    rr=opt.fun
    influence=(rr*(1+(rr/(sig*1.6))**2)**.25)*(opt.jac@np.linalg.pinv(opt.jac.T@opt.jac)[:,0])
    _,ix=np.unique(n,return_inverse=True)
    b=np.bincount(ix,weights=influence)
    err=max(np.linalg.norm(b)*np.sqrt(len(b)/(len(b)-1)),sig*np.sqrt(np.linalg.pinv(opt.jac.T@opt.jac)[0,0]))
    wt=opt.jac[:,0]**2
    cen=np.average(t[use],weights=wt)
    return dict(type=k,t=cen,oc=opt.x[0]*w*86400,err=err*w*86400,n=len(b),depth=opt.x[3],width=opt.x[1]*w,expo=opt.x[2],rms=mad(rr))
def run(key,col):
    tic,s,prod=key
    t,y,cad,name=light(key,col)
    return [dict(tic=tic,sector=s,product=prod,flux=name,cad=cad,**sector(tic,t,y,cad,k)) for k in 'ps']
if __name__=='__main__':
    models={tic:next(a for a in read('r5_pre_orbits.csv') if a['tic']==tic) for tic in ids}
    old={(r['tic'],int(r['sector']),r['type']):float(r['oc_seconds']) for r in times}
    rows=[]
    for key in sorted(paths):
        tic,s,prod=key
        if prod not in ['qlp','ffi']:continue
        for col in ['auto','SAP_FLUX']:
            for row in run(key,col):
                k=row['type'];prior=old.get((tic,s,k))
                pred=predict(models[tic],row['t'],k)
                rows.append(dict(**row,old=prior,pred=pred,difference=row['oc']-pred))
                if prior is None and col=='auto':print(tic,s,prod,k,*(round(q,1) for q in (row['t'],row['oc'],row['err'],pred,row['oc']-pred)),flush=True)
    save('r5_ffi.csv',rows)
    for tic in ids:
        for prod in ['qlp','ffi']:
            for k in 'ps':
                v=np.array([r['oc']-r['old'] for r in rows if r['tic']==tic and r['type']==k and r['product']==prod and r['old'] is not None and r['flux']!='SAP_FLUX'])
                print(tic,prod,k,len(v),np.round([np.median(v),mad(v)],1))
