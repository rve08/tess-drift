from tilt_time import *
def raw(cut='default'):
    a=[]
    for r in csv.DictReader(open(D/(pre+'EPOCH_ASTROMETRY.csv'))):
        vec=lambda k:np.array([float(v) if v.strip() not in ('','null') else np.nan for v in r[k].strip('()').split(',')])
        z=vec('centroid_pos_al');e=vec('centroid_pos_error_al')
        ok=np.array([v.strip()=='true' for v in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(z+e)
        if cut=='all':ok=np.isfinite(z+e)&(np.arange(len(z))>0)
        if ok.sum()<4 or not r['obs_time_bary_corr'] or not r['parallax_factor_al']:continue
        jd=(np.mean(vec('obs_time_tcb')[ok])+float(r['obs_time_bary_corr']))/8.64e13
        theta=np.radians(np.mean(vec('scan_pos_angle')[ok]))
        val=np.median(z[ok])
        if cut=='mean':val=np.mean(z[ok])
        err=max(1.48*np.median(abs(z[ok]-val)),np.median(e[ok]))*1.253/np.sqrt(ok.sum())
        a.append([jd,theta,val,float(r['parallax_factor_al']),err,float(r['g_mag'] or np.nan)])
    out=np.array(sorted(a));out[:,0]=tdb(out[:,0])
    return out
def eclipse_clock():
    s,b,n,t,*_=np.loadtxt('tilt_times.csv',delimiter=',').T
    j=b==0
    z=outer(t)[-1]
    X=np.c_[np.ones(len(t)),n,z]
    ep,dp,lag=np.linalg.lstsq(X[j],(t-n*p)[j],rcond=None)[0]
    return ep,p+dp,lag
def angles(angle):
    return [np.degrees(np.arccos(np.cos(np.radians(i))*np.cos(np.radians(48.29))+np.sin(np.radians(i))*np.sin(np.radians(48.29))*np.cos(np.radians(angle+q-119.653)))) for i in [88.061,91.939] for q in [0,180]]
def make(a,unif=False):
    t,th,y,pf,err,g=a.T
    se=np.ones(len(t)) if unif else np.hypot(err,.05)
    s,c=np.sin(th),np.cos(th)
    dt=(t-936.875)/365.25
    x,v,E,N,Z=outer(t)
    X=np.c_[s,c,dt*s,dt*c,pf,x*s,x*c,v*s,v*c]
    ep,Q,lag=eclipse_clock()
    tim=t-ep-lag*Z
    return X,np.c_[s,c],tim,y,se,Q
def fit(a,unif=False,draw=0):
    X,S,dt,y,err,Q=make(a,unif)
    B=X/err[:,None]
    proj=np.linalg.qr(B)[0]
    def residual(m):return m-proj@(proj.T@m)
    r=residual(y/err)
    def trial(freq):
        phi=2*np.pi*dt*freq
        F=residual(np.c_[np.sin(phi)[:,None]*S,np.cos(phi)[:,None]*S]/err[:,None])
        return [np.dot(q.T@r,q.T@r)/(r@r) for q in [np.linalg.qr(F[:,:2])[0],np.linalg.qr(F)[0]]]
    score=trial(1/Q)
    if draw:
        rng=np.random.default_rng(291145873)
        f=1/Q+rng.choice([-1,1],draw)*rng.uniform(.002,.08,draw)
        null=np.array([trial(j) for j in f])
        print('null',draw,'exceed',np.sum(null>=score,axis=0),'quantiles',np.round(np.percentile(null,[95,99,100],axis=0),4))
        np.savetxt('tilt_null.csv',np.c_[f,null],delimiter=',',header='freq,edge,free')
    phi=dt*2*np.pi/Q
    result=[]
    for F in [np.sin(phi)[:,None]*S,np.c_[np.sin(phi)[:,None]*S,np.cos(phi)[:,None]*S]]:
        M=np.c_[X,F]/err[:,None]
        b=np.linalg.lstsq(M,y/err,rcond=None)[0]
        u=(y/err-M@b)*err
        angle=np.degrees(np.arctan2(b[9],b[10]))%360
        result.append((b,angle,u))
    return score,result
def summary(a,uniform=False,draw=0):
    score,((b,angle,u),(d,ang2,u2))=fit(a,uniform,draw)
    print(len(a),'R2',np.round(score,4),'coeff',np.round(b[9:],4),np.round(d[9:],4),'PA',round(angle,2),round(ang2,2),'RMS',round(np.std(u),4),'tilts',np.round(angles(angle),2))
    if draw:
        print('baseline',np.round(b[:9],4),'r percentiles',np.round(np.percentile(u,[0,5,50,95,100]),3))
        print('outer expected',np.round(np.linalg.lstsq(make(a)[0][:,5:],outer(a[:,0])[2]*np.sin(a[:,1])+outer(a[:,0])[3]*np.cos(a[:,1]),rcond=None)[0],3))
        np.savetxt('tilt_visits.csv',np.c_[a,u,u2],delimiter=',',header='btjd,theta,along,pf,err,g,residual_edge,residual_free')
if __name__=='__main__':
    a=raw();print('clock',eclipse_clock(),'g',np.nanpercentile(a[:,5],[0,50,100]))
    summary(a,draw=5000)
    for u in [raw('mean'),raw('all'),a[:len(a)//2],a[len(a)//2:],a[a[:,5]<np.nanmedian(a[:,5])+.04]]:summary(u)
    summary(a,True)
    arr=[]
    for i in range(len(a)):
        z,(l,o)=fit(np.delete(a,i,axis=0))
        arr.append([*z,l[1],o[1]])
    print('drop',np.round(np.percentile(arr,[0,50,100],axis=0),4))
