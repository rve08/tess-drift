from slide_data import *
from scipy.stats import chi2
def clean(a):
    if a.size==0:raise ValueError('no matched positions')
    ok=np.isfinite(a[:6].sum(axis=0))&(a[2]<3)
    a=a[:,ok]
    if a.shape[1]<12:raise ValueError('fewer than 12 matched positions')
    # reject only gross centroid failures, independent of brightness
    for _ in range(2):
        t,y,err,th,pl,g,col,flag,cf=a
        x=(t-2600)/1000;sn,cs=np.sin(th),np.cos(th)
        X=np.c_[sn,cs,x*sn,x*cs,pl]
        z=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
        med=np.median(z);sd=max(.15,1.4826*np.median(abs(z-med)))
        a=a[:,abs(z-med)<8*sd]
    return a
def light(g):
    g0=np.percentile(g,10)
    r=10**(.4*(g-g0))-1
    return r
def prepare(a,q,extra=False):
    t,y,err,th,pl,g,col,flag,cf=a
    sn,cs=np.sin(th),np.cos(th)
    x=(t-2600)/1000
    u,v,_=shape(t,*q)
    sky=np.c_[sn,cs]
    O=np.c_[sn*u,cs*u,sn*v,cs*v]
    base=np.c_[sky,x[:,None]*sky,pl]
    if extra:base=np.c_[base,x[:,None]**2*sky,np.sin(3*th),np.cos(3*th),np.nan_to_num(col-np.nanmedian(col)),np.nan_to_num(cf)]
    X=np.c_[base,O]
    w=1/np.hypot(err,.075)
    return y*w,X*w[:,None],np.c_[sky,O]*w[:,None],w
def statistic(res,XX,B,w,dd,details=False):
    Q=np.linalg.qr(XX,mode='reduced')[0]
    v=res-Q@(Q.T@res)
    W=dd[:,:,None]*B[None,:,:]
    W-=Q@(Q.T@W)
    R=np.linalg.qr(W,mode='reduced')[0]
    f=R.transpose(0,2,1)@v
    gain=np.sum(f[:,2:]**2,axis=1)
    chi=np.maximum(0,v@v-np.sum(f*f,axis=1))
    dof=max(1,len(v)-XX.shape[1]-6)
    score=gain/np.maximum(1,chi/dof)
    if not details:return score
    i=0
    X=np.c_[XX,B*dd[i,:,None]]
    co=np.linalg.lstsq(X,res,rcond=None)[0]
    cov=np.linalg.pinv(X.T@X)*max(1,chi[i]/dof)
    e=np.sqrt(abs(np.diag(cov)))
    zj=(res-X@co)
    zn=v-R[i,:,:2]@f[i,:2]
    baselev=np.sum(Q*Q,axis=1)+np.sum(R[i,:,:2]**2,axis=1)
    lev=baselev+np.sum(R[i,:,2:]**2,axis=1)
    left=chi[i]-zj**2/np.maximum(1-lev,1e-8)
    dchi=gain[i]+chi[i]-zn**2/np.maximum(1-baselev,1e-8)-left
    drops=dchi/np.maximum(1,left/max(1,dof-1))
    S=co[-4:].reshape(2,2)
    svals=np.linalg.svd(S,compute_uv=False)
    return dict(score=score[0],drop=drops.min(),ratio=drops.min()/max(score[0],.0001),plx=co[4],eplx=e[4],alpha=svals[0],minor=svals[1],cosang=(S[0]@S[1])/np.prod(np.maximum(1e-6,np.linalg.norm(S,axis=1))),static=np.linalg.norm(co[-6:-4]),fixed=np.sum(f[i,:2]**2)/max(1,chi[i]/dof),rms=np.std(zj/w),worst=int(np.argmin(drops)),red=chi[i]/dof,coeff=S.ravel().tolist(),baseorbit=co[-10:-6].tolist())
def evaluate(s,n=399,extra=False,omit=None,plant=False):
    a,b,sol=data(s)
    a=clean(a)
    if omit is not None:a=a[:,omit]
    if a.shape[1]<20:raise ValueError('fewer than 20 usable position visits')
    g=a[5]
    dn=light(g)
    rng=np.random.default_rng(int(s)%2**32+67)
    faint=dn>max(.025,np.percentile(dn,50)+.012)
    dd=np.array([dn]+[rng.permutation(dn) for _ in range(n)])
    peaks=[];scores=[]
    for j,z in enumerate(sol):
        h=prepare(a,z['q'],extra)
        stat=statistic(*h,dd[:1],True)
        stat.update(which=j,period=z['q'][0],ecc=z['q'][1],K=z['k'],rv_rms=z['rms'])
        peaks.append(stat)
        scores.append(statistic(*h,dd))
    sc=np.max(scores,axis=0);best=peaks[np.argmax(sc[:1] if len(scores)==1 else np.array(scores)[:,0])]
    pval=sum(sc>=sc[0])/len(sc)
    r=dict(tic=ids[s]['tic'],source=s,control=ids[s]['tic'] in C,N=len(g),nf=int(faint.sum()),contrast=dn.max(),flagged=int(a[7].sum()),nrv=b.shape[1],nsol=len(sol),p=pval,nshuffle=n,**best)
    if plant:
        # remove measured variable position term before planting both signs;
        # use shuffled residuals with original light sampling
        h=prepare(a,sol[0]['q'])
        y,X,B,w=h
        M=np.c_[X,B*dn[:,None]]
        res=y-M@np.linalg.lstsq(M,y,rcond=None)[0]
        null=y-res-M[:,-4:]@np.linalg.lstsq(M,y,rcond=None)[0][-4:]
        Q=np.linalg.qr(M)[0]
        zz=np.stack([rng.permutation(res) for _ in range(20)],axis=1)
        for amplitude in (1,5):
            nrec=0
            for i in range(20):
                angle=i*tau/20;cs=np.cos(angle);sn=np.sin(angle)
                orient=np.array([cs,sn,-.25*sn,.25*cs])*(-1)**i
                signal=M[:,-4:]@orient*amplitude
                fake=null+signal+zz[:,i]
                z=statistic(fake,X,B,w,dd[:1],True)
                nrec+=int(z['score']>=25 and z['drop']>=.5*z['score'] and z['drop']>=12 and faint.sum()>=4)
            r['inj'+str(amplitude)]=nrec
    return r,sc
def passes(r):return r['nf']>=4 and r['p']<=.005 and r['score']>=25 and r['drop']>=12 and r['ratio']>=.5
if __name__=='__main__':
    for s in ids:
        if ids[s]['tic'] in C:
            for extra in [False,True]:
                z,sc=evaluate(s,1999,extra=extra,plant=not extra)
                print({k:round(float(v),4) if type(v) in (float,np.float64) else v for k,v in z.items() if k not in ['coeff','baseorbit']},'passed',passes(z))
