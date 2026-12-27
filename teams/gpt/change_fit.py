from slide_data import *
from astropy.time import Time
import zipfile,io
from scipy import sparse
from scipy.ndimage import gaussian_filter1d
dest=R/'change'
dest.mkdir(exist_ok=True)
def known():
    z=zipfile.ZipFile('../grok/cache/novelty_four/zenodo/74_star_pairs_changing_eclipses.zip')
    out={'201634173':'Liang'}
    for n in z.namelist():
        if 'table1_' in n or 'table2_' in n:
            for a in csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))):
                label='Stasiulis '+('clear' if 'table1_' in n else 'probable')
                out[a['tic']]=out[a['gaia_dr4_id']]=label
    return {s:out.get(s,out.get(r['tic'],'')) for s,r in ids.items()}
def loadstar(s):
    sol=data(s)[2][0]
    q=sol['q'];p,e,m,w=q
    a=[]
    for r in read(s,kinds[1]):
        if int(r['g_n_obs'] or 0)<5 or min(val(r,k+'_flux_over_error') if r[k+'_flux_over_error'] else 0 for k in ('g','bp','rp'))<20:continue
        a.append([val(r,'g_obs_time')]+[val(r,k+'_flux') for k in ('g','bp','rp')])
    d=np.array(sorted(a))
    if len(d)<15:raise ValueError('fewer than 15 visits with all colours')
    t0=d[:,0];Y=d[:,1:];Y=1-Y/np.median(Y,axis=0)
    t=Time(t0+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    v=shape(t0,*q)[1]
    amp=sol['k']*p*np.sqrt(1-e*e)/tau/299792.458
    return t,Y,t-amp*v,p,amp,q
def dist(v):return (v+.5)%1-.5
def model(ph,u):
    a,b,w,h=u
    return np.column_stack([np.exp(-.5*(dist(ph-c)/d)**2) for c,d in ((a,w),(b,h))])
def design(ph,D,x):
    return np.column_stack([np.ones(len(ph)),x,np.cos(ph*tau),np.sin(ph*tau),np.cos(ph*2*tau),np.sin(ph*2*tau),D])
def fit(t,y,p):
    x=(t-t.mean())/np.ptp(t)
    ph=(t-2000)/p
    # Candidate minima by smoothed profile at each trial drift
    seeds=[]
    for g in np.linspace(-.20,.20,21):
        i=((ph+x*g)%1*64).astype(int)
        a,b=[gaussian_filter1d(np.bincount(i,v,minlength=64),1.25,mode='wrap') for v in (y,np.ones(len(t)))]
        z=a/(b+.3)
        f=(np.arange(64)+.5)/64
        j=z.argmax(); l=np.where(abs(dist(f-f[j]))>.29,z,-np.inf).argmax()
        seeds.append((z[j]+z[l]*.6,g,f[j],f[l]))
    best=None
    for _,g,a,b in sorted(seeds,reverse=True)[:3]:
        def resid(q,full=False):
            u=ph+x*q[0];D=model(u,q[1:])
            X=design(u,D,x)
            co=np.linalg.lstsq(X,y,rcond=None)[0]
            rr=y-X@co
            if full:return rr,X,co
            return np.r_[rr,np.minimum(co[-2:],0)*3]
        f=least_squares(resid,[g,a,b,.035,.035],bounds=([-.2,a-.10,b-.10,.006,.006],[.2,a+.10,b+.10,.115,.115]),max_nfev=100)
        rr,X,co=resid(f.x,True)
        if best is None or f.cost<best[0]:best=(f.cost,f.x,X,f.success)
    _,q,X,ok=best
    if not ok:raise ValueError('shape failed to converge')
    return q,X
def perms(t,n,rng):
    a=np.tile(np.arange(len(t)),(n+1,1))
    u=np.floor((t-t.min())/183)
    for k in np.unique(u):
        j=np.where(u==k)[0];a[1:,j]=rng.permuted(a[1:,j],axis=1)
    return a
def mad(x):return np.median(abs(x-np.median(x,axis=0)),axis=0)*1.4826
def drift(t,X,Y,P,idx):
    x=(t-t.mean())/np.ptp(t)
    D=X[:,-2:]
    B=np.linalg.pinv(X);co=B@Y;d=co[-2:]
    rr=Y-X@co
    sig=np.maximum(mad(rr),[.0015,.004,.004])
    rr=np.clip(rr/sig,-5,5)
    sn=d/np.linalg.norm(B[-2:],axis=1)[:,None]/sig
    eligible=len(t)>=40 and (sn>=3).all() and ((D>.4).sum(axis=0)>=4).all()
    halves=all(((D[j]>.4).sum(axis=0)>=1).all() for j in [x<=0,x>0])
    R0=rr[idx].transpose(1,2,0)
    depth=D@(d/sig)
    inj=depth*x[:,None]
    S=[]
    for A in [x[:,None],np.c_[np.sin(t*tau/P),np.cos(t*tau/P)]]:
        # linear partial regression with two depth templates per basis
        H=np.einsum('ij,ik->ijk',D,A).reshape(len(t),-1)
        H-=X@(B@H)
        inv=np.linalg.pinv(H)
        U=np.einsum('it,tbk->ibk',inv,R0).reshape(2,-1,3,len(idx))
        cov=np.linalg.pinv(H.T@H)
        # common fractional fit across colours and eclipses
        J=(depth[:,:,None]*A[:,None,:]).reshape(len(t),-1)
        J-=X@(B@J)
        J=J.reshape(len(t)*3,-1)
        K=np.linalg.pinv(J)
        common=K@R0.reshape(-1,len(idx))
        c=K@inj.ravel()
        offsets=np.r_[0,.02,.05,.1,.2][:,None]*np.where(np.arange(len(idx))%2,1,-1)
        z=common[None,:,:]+offsets[:,None,:]*c[None,:,None]
        du=(inv@inj).reshape(2,-1,3)
        vals=U[None,:,:,:,:]+du[None,:,:,:,None]*offsets[:,None,None,None,:]
        agree=(np.einsum('seabk,sak->sebk',vals,z)>0).all(axis=(1,2))
        score=np.linalg.norm(np.einsum('ta,sak->stk',J,z),axis=1)/np.sqrt(3)
        if not eligible or (A.shape[1]==1 and not halves):score[:]=0
        S.append((np.where(agree,score,0),common[:,0],U[:,:,:,0]))
    return dict(test=np.maximum(S[0][0],S[1][0]),lin=S[0][1],swing=S[1][1],linear6=S[0][2],swing6=S[1][2],scores=[u[0][0,0] for u in S],d=d,sn=sn,counts=(D>.4).sum(axis=0),eligible=eligible,halves=halves,rr=rr)
def boxes(t,r,idx,p):
    t=t-t.min()
    y=r.mean(axis=1);y-=y.mean()
    YY=y[idx].T.astype('f')
    F=np.arange(1/15,1,.05/np.ptp(t))
    F=F[np.logical_and.reduce([abs(F-k/p)>2/np.ptp(t) for k in [.25,.333333,.5,1,1.5,2,3,4,5]])]
    peak=np.zeros(len(idx));mode=(0,0)
    for j in range(0,len(F),800):
        f=F[j:j+800]
        q=f[:,None]*t
        cyc=np.floor(q).astype(int)
        a=(10*(q-cyc)).astype(int)+np.arange(len(f))[:,None]*10
        b=np.arange(len(t));nrow=len(f)*10
        M=sparse.csr_matrix((np.ones(a.size,dtype='f'),(a.ravel(),np.tile(b,len(f)))),shape=(nrow,len(t)))
        n=np.bincount(a.ravel(),minlength=nrow)
        other=np.arange(nrow).reshape(-1,10)[:,np.r_[5:10,0:5]].ravel()
        new=np.ones_like(a,dtype=bool)
        # exact count of distinct (bin,cycle) combinations
        same=np.unique(a.ravel()*(int(t.max())+2)+cyc.ravel())//(int(t.max())+2)
        good=(n>=4)&(np.bincount(same,minlength=nrow)>=3)
        sig=np.sqrt(np.maximum(.001,n+.25*n[other]-(n+.5*n[other])**2/len(t)))
        Y=M@YY
        z=(Y+.5*Y[other])/sig[:,None]
        z[~good]=0
        k=z[:,0].argmax()
        if z[k,0]>peak[0]:mode=(1/f[k//10],(k%10+.5)/10)
        peak=np.maximum(peak,z.max(axis=0))
    return peak,mode
def run(s,n=399):
    fn=dest/(s+'.npz')
    if fn.exists():return
    rng=np.random.default_rng(int(s)+41)
    t,Y,tc,P,amp,orbit=loadstar(s)
    p=float(ids[s]['P_in'])
    par,X=fit(tc,Y[:,0],p)
    idx=perms(t,n,rng)
    d=drift(t,X,Y,P,idx)
    b,m=boxes(t,d['rr'],idx,p)
    np.savez(fn,par=par,box=b,mode=m,t=t,tc=tc,P=P,amp=amp,orbit=orbit,X=X,Y=Y,**d)
if __name__=='__main__':
    print('known',[(ids[s]['tic'],v) for s,v in known().items() if v])
    for i,s in enumerate(ids):
        if len(sys.argv)>1 and i>=int(sys.argv[1]):break
        try:
            run(s);print(i,s,'ok',flush=True)
        except Exception as e:
            import traceback
            traceback.print_exc()
            with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([ids[s]['tic'],'','','job41',str(e)])
            if i<3:raise
