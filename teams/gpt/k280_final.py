from k280_physical import *
def profile():
    a=Model(ffi=True,inner=True)
    out=[]
    for pht,prior in [('shape',None),('actual',None),('shape',(1.35,.25))]:
        f=Physical(a,phot=pht,prior=prior)
        b=f.fit()
        for branch in [np.arange(11,8.9,-.2),np.arange(11.2,17,.2)]:
            x=b.x
            for p in branch:
                fun=lambda v:f.fun(np.r_[p,v])
                z=least_squares(fun,x[1:],bounds=([.001,-100,-100,-.9999,-100,.1,.1,.035,1.8],[.9,100,100,.9999,100,20,20,.995,3]),x_scale='jac')
                x=np.r_[p,z.x]
                f.fun(x)
                out.append(dict(phot=pht,prior=str(prior),delta=2*z.cost-2*b.cost,**f.d))
        for lim in [1,3.84]:
            rows=[r for r in out if r['phot']==pht and r['prior']==str(prior) and r['delta']<=lim]
            print(pht,prior,lim,[(k,round(float(min(r[k] for r in rows)),3),round(float(max(r[k] for r in rows)),3)) for k in ('year','e','inc','m3','mEB')])
    write('physical_profile',out)
def phasecheck():
    phi=phase(m.A.t)
    sh,sol=m.compute(q0)
    h,r=sol[2]
    base=h*sh[2]
    d=m.detail(q0)
    scale=base*(1+d['aEB']*d['plx']/abs(h))
    # residualize the test vector against the local orbital tangent and astrometric nuisance terms
    J=least_squares(m.resid,q0).jac
    Q=np.linalg.qr(J)[0]
    x=m.resid(q0)
    def score(p):
        p=(p+.5)%1-.5
        loss=.028*np.exp(-np.log(2)*abs(p/.01762)**3.59)+.0035*np.exp(-np.log(2)*abs((abs(p)-.5)/.01788)**3.49)
        g=m.A.proj(scale*loss/(1-loss))
        g-=m.A.proj(sh[2])*(m.A.proj(sh[2])@g/np.linalg.norm(m.A.proj(sh[2]))**2)
        b=np.r_[np.zeros(m.j),g]
        b-=Q@(Q.T@b)
        return b@x/np.linalg.norm(b)
    scan=np.array([score(phi+i/1000) for i in range(1000)])
    print('observed score, best offset, best, outside +-0.05 max',scan[0],scan.argmax()/1000,scan.max(),max(scan[50:951]))
    np.savetxt('k280_phases.txt',scan)
if __name__=='__main__':phasecheck();profile()
