from slide_test import *
def joint(s):
    a,b,ls=data(s)
    r=json.loads((R/(s+'.json')).read_text())
    a=clean(a)
    t,y,err,th,pl,g,col,flag,cf=a
    sn,cs=np.sin(th),np.cos(th)
    dt=(t-2600)/1000
    base=np.c_[sn,cs,sn*dt,cs*dt,pl]
    dn=light(g)
    rt,ry,re=b
    p=float(ids[s]['P_in'])
    inner=tau*(rt-2600)/p
    X=np.c_[np.ones(len(rt)),np.sin(inner),np.cos(inner)]
    best=None
    for j,z in enumerate(ls):
        q0=z['q']
        W=1/np.hypot(err,.075)
        # robust RV scale and residualized ephemeris
        sr=np.hypot(re,max(1.5,min(9,z['rms']*.75)))
        Y,B,Z,w=prepare(a,q0)
        A=np.c_[B,Z[:,2:]*dn[:,None]]
        co=np.linalg.lstsq(A,Y,rcond=None)[0]
        u=co[-4:];d=co[-8:-4]
        val=np.clip(u@d/max(.01,u@u),-2,1.2)
        orient=np.arctan2(u[1],u[0])
        def result(x,detail=False):
            P,e,m,w,theta,ci,h,l=x
            U,V,_=shape(t,P,e,m,w)
            ca=np.cos(theta);sa=np.sin(theta)
            zsky=l*(h+dn)*((sn*ca+cs*sa)*U+ci*(-sn*sa+cs*ca)*V)
            c=np.linalg.lstsq(base*W[:,None],(y-zsky)*W,rcond=None)[0]
            rr=y-zsky-base@c
            vel=shape(rt,P,e,m,w)[2]
            M=np.c_[X,vel]
            alpha=np.linalg.lstsq(M/sr[:,None],ry/sr,rcond=None)[0]
            rvres=ry-M@alpha
            if detail:return c,alpha,rr,rvres
            return np.r_[rr*W,rvres/sr]
        for ci in [-.5,.5]:
            initial=[*q0,orient,ci,val,np.clip(np.linalg.norm(u[:2]),.02,120)]
            fit=least_squares(result,initial,bounds=([12,0,-12,-12,-14,-.99,-4,.001],[22000,.93,15,15,14,.99,3,200]),x_scale=[q0[0]*.1,.2,1,1,1,.4,.4,1],max_nfev=120,loss='soft_l1',f_scale=2)
            if best is not None and best['cost']<=fit.cost:continue
            pp,e,m,w,theta,ci,h,l=fit.x
            c,alpha,rr,rvres=result(fit.x,True)
            k=alpha[-1]
            # if negative RV flip w and both sky axes
            if k<0:k=-k;w+=np.pi;theta+=np.pi
            ax=k*pp*86400*np.sqrt(1-e*e)/tau/149597870.7/np.sqrt(1-ci*ci)
            ab=l*(1-h)/c[4]
            ratio=ab/ax
            f=l/(c[4]*(ab+ax))
            mass=(ab+ax)**3/(pp/365.25)**2
            cov=np.linalg.pinv(fit.jac.T@fit.jac,rcond=1e-14)
            best=dict(tic=r['tic'],cost=fit.cost,q=[pp,e,m,w],K=k,perr=np.sqrt(cov[0,0]),ci=ci,h=h,theta=theta,slide=l,plx=c[4],ratio=ratio,thirdlight=f,totalM=mass,ast_rms=rr.std(),rv_rms=rvres.std(),rv_epoch=rt.mean())
    return best
if __name__=='__main__':
    for tic in sys.argv[1:] or C:
        s=next(k for k in ids if ids[k]['tic']==tic)
        z=joint(s)
        print(tic,'P e eP K ci h slide plx ratio beta M ast rv',np.round([*z['q'][:2],*[z[k] for k in ['perr','K','ci','h','slide','plx','ratio','thirdlight','totalM','ast_rms','rv_rms']]],3),flush=True)
        (R/('joint_'+s+'.json')).write_text(json.dumps(z))
