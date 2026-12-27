from tri_light import *
from astropy.time import Time
seeds={'127011022':[(1495.45,.055,.10),(1496.58,.055,.10),(1493.327,.07,.165),(1494.75,.07,.114)]}
seeds['187663930']=[(1493.93,.085,.29),(1492.66,.08,.07),(1508.47,.05,.016),(1509.26,.05,.012)]
seeds['202664216']=[(1766.59,.05,.22),(1767.59,.05,.04),(1767.32,.05,.27),(1769.32,.05,.18)]
def mad(x):return 1.4826*np.median(abs(x-np.median(x)))
def evaluate(t,params,P,cad=0):
    out=[]
    for j,(ep,w,d,b) in enumerate(params):
        p=P[j//2]
        x=(t-ep+p/2)%p-p/2
        y=np.zeros_like(t);i=abs(x)<w*4
        if cad>.004:
            z=x[i,None]+cad*np.linspace(-.4,.4,5)
            y[i]=-d*np.exp(-np.log(2)*abs(z/w)**b).mean(axis=1)
        else:y[i]=-d*np.exp(-np.log(2)*abs(x[i]/w)**b)
        out.append(y)
    return np.array(out)
def mod(t,P):
    return np.column_stack([np.ones(len(t))]+[fun(2*np.pi*t*q/p) for p in P for q in (1,2) for fun in (np.cos,np.sin)])
def fit(tic):
    P=periods(tic); pars=[];sectors=[]
    for sec,t,y,cad in get(tic):
        s0=np.array([(*r,2.4) for r in seeds[tic]])
        lo=s0*[1,.45,.08,0]+[-.10,0,0,1.3]
        hi=s0*[1,2.5,2.5,0]+[.10,0,0,6]
        # two shape parameters and free depth for each minimum per sector
        X=mod(t,P)
        sig=max(.0003,mad(np.diff(y))/np.sqrt(2))
        def fun(q):
            a=q[:16].reshape(4,4)
            return evaluate(t,a,P,cad).sum(axis=0)+X@q[16:]-(y-1)
        f=least_squares(fun,np.r_[s0.ravel(),np.zeros(X.shape[1])],bounds=(np.r_[lo.ravel(),np.full(X.shape[1],-.2)],np.r_[hi.ravel(),np.full(X.shape[1],.2)]),x_scale='jac',loss='soft_l1',f_scale=sig*1.6,max_nfev=150)
        if not f.success:raise ValueError((tic,sec,'fit'))
        shape=f.x[:16].reshape(4,4); pars.append(shape)
        print(sec,'sigma',round(sig,5),'rms',round(mad(f.fun),5),'shapes',np.round(shape,6))
        sectors.append((sec,t,y,cad,sig,shape,f.x[16:]))
    shape=np.median(pars,axis=0)
    np.savetxt('tri_shape'+tic+'.csv',shape,delimiter=',')
    rows=[]
    for sec,t,y,cad,sig,ss,bg in sectors:
        X=mod(t,P)
        mid=np.median(t)
        def model(q):
            a=ss.copy()
            a[:,0]=shape[:,0]+np.repeat(q[:2],2)
            a[:,2]=q[4:8]
            v=np.zeros(len(t))
            for j in (0,1):
                g=t-q[2+j]*(t-mid)/10
                v+=evaluate(g,a,P,cad)[j*2:j*2+2].sum(axis=0)
            return v+X@q[8:]-(y-1)
        init=np.r_[(ss[:,0]-shape[:,0]).reshape(2,2).mean(axis=1),0,0,ss[:,2],bg]
        f=least_squares(model,init,x_scale='jac',loss='soft_l1',f_scale=1.6*sig)
        assert f.success
        cov=np.linalg.pinv(f.jac.T@f.jac)
        # 0.1-day cluster covariance accounts for correlated points
        infl=(f.jac@cov[:,:4])*f.fun[:,None]
        g=np.floor((t-t[0])*10).astype(int)
        sums=np.array([np.bincount(g,weights=u) for u in infl.T])
        C=sums@sums.T+cov[:4,:4]*sig**2*.25
        for j in [0,1]:
            # represent slope + central offset as two effectively independent times
            var1,var2=C[j,j],C[j+2,j+2]
            shift=-C[j,j+2]/var2
            width=np.sqrt(max(.01,var1/var2-shift**2))
            for u in [shift-width,shift+width]:
                tm=mid+10*u
                val=86400*(f.x[j]+u*f.x[j+2])
                err=np.hypot(10,86400*np.sqrt(var1+u*u*var2+2*u*C[j,j+2]))
                rows.append([sec,j,tm,val,err])
    np.savetxt('tri_times'+tic+'.csv',rows,delimiter=',',header='sector,pair,btjd,oc_sec,sigma_sec')
    print(np.round(rows,2))
if __name__=='__main__':fit(sys.argv[1])
