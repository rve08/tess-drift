from slide_test import *
from scipy.optimize import minimize_scalar
import io
def retrieve(tic):
    dest=R/(tic+'_asas.csv')
    if dest.exists():return dest
    if tic in C:return Path('../gemini/cache/hidden')/('asassn_'+tic+'.csv')
    ob=next(r for r in L if r['tic']==tic)
    url='https://asassn-v3.ifa.hawaii.edu/v3/'
    r=requests.get(url+'resolve?q=TIC%20'+tic,timeout=80)
    r.raise_for_status()
    (R/(tic+'_match.json')).write_bytes(r.content)
    j=r.json()
    can=j if isinstance(j,list) else j.get('candidates',j.get('data',[j]))
    print(tic,str(can)[:230],flush=True)
    if not can:raise ValueError('no match')
    v=can[0]
    cid=v.get('star_id',v.get('id',v.get('asas_sn_id')))
    if not cid:raise ValueError('no ASAS-SN id')
    if 'ra' in v and 'dec' in v:
        sep=3600*np.hypot((float(v['ra'])-float(ob['ra']))*np.cos(np.deg2rad(float(ob['dec']))),float(v['dec'])-float(ob['dec']))
        if sep>10:raise ValueError('match beyond 10 arcseconds')
    r=requests.get(url+'stars/'+str(cid)+'/lc?format=csv&cols=full',timeout=175)
    r.raise_for_status()
    if 'bjd,mag' not in r.text:raise ValueError('no ASAS-SN BJD')
    dest.write_bytes(r.content)
    return dest
def getlight(tic,band):
    rows=list(csv.DictReader([s for s in retrieve(tic).read_text(encoding='utf8').splitlines() if not s.startswith('#')]))
    good=[r for r in rows if r['band']==band and r['quality']=='0' and r['detected']=='1' and r['mag_err'] and 0<float(r['mag_err'])<.08]
    if len(good)<100:raise ValueError('too few ASAS-SN data')
    t,y,e=np.array([[float(r[k]) for k in ['bjd','mag','mag_err']] for r in good]).T
    # express time in Gaia observation days TCB approximately
    t-=2455197.5;t+=.00019+1.55052e-8*t
    c=np.array([r['camera'] for r in good])
    return t,y,e,c
def timing(s,band='g',Nh=8,joint=False):
    tic=ids[s]['tic'];t,y,e,cam=getlight(tic,band)
    r=json.loads((R/(s+'.json')).read_text())
    p0=float(ids[s]['P_in'])
    a,b,ls=data(s)
    orbit=ls[r['which']]
    if joint:
        orb=json.loads((R/('joint_'+s+'.json')).read_text())
        orbit=dict(q=orb['q'],k=orb['K'])
    q=orbit['q']
    mid=t.mean()
    U,V,rv=shape(t,*q)
    K=orbit['k'];amp=K*86400*q[0]*np.sqrt(1-q[1]**2)/tau/299792.458
    w=1/np.hypot(e,.014)
    cams=np.unique(cam)
    X=(cam[:,None]==cams).astype(float)
    def design(p,lag=0,n=Nh):
        z=tau*(t-mid-lag*V/86400)/p
        z=z[:,None]*np.arange(1,n+1)
        return np.c_[X,np.sin(z),np.cos(z)]
    def merit(p):
        A=design(p,n=4)*w[:,None]
        err=y*w-A@np.linalg.lstsq(A,y*w,rcond=None)[0]
        return err@err
    dp=max(2e-5,p0*p0/np.ptp(t)*.18)
    # allow for tabular period rounding
    grid=np.linspace(p0-dp,p0+dp,101)
    j=np.argmin([merit(p) for p in grid])
    p=minimize_scalar(merit,bounds=(grid[j]-dp/40,grid[j]+dp/40),method='bounded',options={'xatol':1e-12}).x
    lag=0
    z=w.copy()
    for _ in range(8):
        A=design(p,lag)
        c=np.linalg.lstsq(A*z[:,None],y*z,rcond=None)[0]
        res=y-A@c
        # derivative in magnitudes per second of phase delay
        der=(A[:,-2*Nh:-Nh]@(np.arange(1,Nh+1)*c[-Nh:])-A[:,-Nh:]@(np.arange(1,Nh+1)*c[-2*Nh:-Nh]))*tau/(p*86400)
        B=np.c_[A,der*(t-mid)/1000,der*V]
        J=np.linalg.pinv(B*z[:,None])*z[None,:]
        step=J@res
        if _<7:
            p+=step[-2]*p/(1000*86400)
            lag+=step[-1]
            z=w/np.sqrt(1+(res*w/4)**2)
    # cluster by 10-day block
    block=np.floor((t-t.min())/10).astype(int)
    se=np.linalg.norm(np.bincount(block,weights=J[-1]*res))
    A=B[:,:-1]*z[:,None]
    project=lambda f:f-A@(np.linalg.pinv(A)@f)
    no=project(y*z)
    def gain(V):
        g=project(der*z*V)
        return (no@g)**2/(g@g)
    # waveform is locally linearized around final lag. Compare shifts after restoring lag
    no=project((y+der*lag*V)*z)
    true=gain(V);rng=np.random.default_rng(116)
    F=[]
    for _ in range(500):
        P=rng.uniform(80,4000)
        F.append(shape(t,P,rng.uniform(0,.65),rng.uniform(0,tau),rng.uniform(0,tau))[1])
    trial=np.column_stack(F)
    G=project((der*z)[:,None]*trial)
    powers=(no@G)**2/np.sum(G*G,axis=0)
    tab=[]
    for year in np.unique(np.floor(t/180)):
        sel=np.floor(t/180)==year
        if sel.sum()<25:continue
        wt=z[sel]*der[sel]
        if wt@wt<1e-14:continue
        tab.append([np.average(t[sel],weights=wt**2),np.sum(sel),np.average(V[sel]*lag,weights=wt**2),np.dot(wt,res[sel]*z[sel])/np.dot(wt,wt)])
    name=f'slide_{tic}_{band}_{Nh}'+('_joint' if joint else '')
    np.savetxt(name+'.csv',tab,delimiter=',',header='tcb_days,n,predicted_s,residual_s')
    d=dict(tic=tic,band=band,nh=Nh,joint=joint,n=len(t),p=p,depth=np.ptp(B[:,:len(c)]@c),rvscale=amp,lag=lag,err=se,ratio=lag/amp,e_ratio=se/amp,better=int(sum(powers>=true)))
    (R/(name+'.json')).write_text(json.dumps(d))
    print(tic,band,Nh,'n P depth RVscale lag_s err ratio ratioerr shuffled',len(t),round(p,9),round(d['depth'],3),*[round(v,3) for v in (amp,lag,se,lag/amp,se/amp)],sum(powers>=true),flush=True)
    return d
if __name__=='__main__':
    for tic in sys.argv[1:] or C:
        s=next(k for k in ids if ids[k]['tic']==tic)
        for band,nh in [('g',8),('g',5),('V',6)]:
            try:timing(s,band,nh)
            except Exception as e:print(tic,band,str(e)[:160],flush=True)
