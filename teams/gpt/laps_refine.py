from laps_joint import *
def refine(key,noise=False,steps=52,held=None):
    J=Joint(ids[2],0,key,key,noise,steps)
    if held:
        for u in J.us:
            p,e,tp,w,dp,dt=u.pi
            u.pi=(p,e+held[0]*float(stars[ids[2]]['e_err']),tp,w+held[1]*np.radians(float(stars[ids[2]]['omega_err'])),dp,dt)
    src=next(r for r in read('laps_joint.csv') if r['tic']==ids[2] and r['flip']=='0' and float(r['nodeA'])==key)
    x0=extract(src)
    active=[2,3,6,7,8,9,10,11]
    pinvs=[]
    for u in J.us:
        pinvs.append(np.linalg.pinv(u.a.W@u.own)@u.a.W)
    def full(y):
        x=x0.copy()
        x[active]=y
        for k,u in enumerate(J.us):
            for _ in range(2):
                z=J.separate(x,k)
                x[4*k:4*k+2]-=pinvs[k]@u.pred(z,k,steps)/D
        return x
    def fun(y):return J.resid(full(y))
    def jac(y):
        d=np.array([.00002,.0001,.00002,.0001,.0003,.001,.001,.002])
        orig=fun(y)
        return np.array([(fun(y+r)-orig)/h for r,h in zip(np.diag(d),d)]).T
    b=least_squares(fun,x0[active],bounds=([-.06,-.09]*2+[.10,-2,-2,1.2],[.06,.09]*2+[.9,2,2,10]),jac=jac,x_scale='jac',max_nfev=25,ftol=1e-6)
    x=full(b.x)
    cov=np.linalg.pinv(b.jac.T@b.jac)
    q=J.us[0].config(J.separate(x,0))
    def values(y):
        f,dp,dt,m=y[-4:]
        p,e,t,w,pe,te=orbit(ids[2])
        A=499.004784*np.sin(J.us[0].inc)*(((p+pe*dp)/365.25)**2*m)**(1/3)
        return np.r_[A*f,A*(1-f),f/(1-f),m,p+pe*dp,t+te*dt]
    v=values(b.x)
    grad=np.array([(values(b.x+r)-v)*1e5 for r in np.eye(8)*1e-5])
    err=np.sqrt(np.diag(grad.T@cov@grad))
    check=[]
    for k,u in enumerate(J.us):
        arr=J.separate(x,k)
        dt=u.pred(arr,k,steps)-u.pred(arr,k,steps*2)
        check.append(max(abs(dt-u.own@(pinvs[k]@dt))))
    print('node',key,'noise',noise,'chi',2*b.cost,'val',np.round(v,3),'err',np.round(err,3),'step',check,flush=True)
    names=['A','B','ratio','mass','P','tp']
    return dict(node=key,noise=noise,chi=2*b.cost,**dict(zip(names,v)),**dict(zip(['err'+k for k in names],err)),**{'x'+str(i):z for i,z in enumerate(x)},errstep=max(check))
if __name__=='__main__':
    out=[]
    for noise in [False,True]:
        for node in [np.pi,0]:
            out.append(refine(node,noise))
            save('laps_refine.csv',out)
