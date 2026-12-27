
import sys,time;sys.path.insert(0,'/home/claude/rv/bv');from td import *
sd=int(sys.argv[1]);TM=float(sys.argv[2]);A=np.load(D+'te_1.npy');t0=time.time();b=None
for a in A[sd-1:6:2]:
    p=a[1:]
    for _ in range(3): r=least_squares(res,p,x_scale=sc,bounds=(lb,ub),loss='soft_l1',f_scale=3,max_nfev=40,diff_step=1e-6);p=fixtrend(r.x)
    r=least_squares(res,p,x_scale=sc,bounds=(lb,ub),loss='soft_l1',f_scale=3,max_nfev=40,diff_step=1e-6)
    if b is None or r.cost<b.cost:b=r
p=b.x;d,rv_,z,o=res(p,full=True);print('polished chi2 %.1f times %.0f/%d speeds %.0f/%d scales inner %.2f outer %.2f'%(2*b.cost,(d**2).sum(),n,(rv_**2).sum(),len(v),z[1],z[2]),dict(zip(N,p.round(4).tolist())),flush=True)
np.save(D+f'pol_{sd}.npy',np.r_[2*b.cost,p])
rho=lambda r:(2*9*(np.sqrt(1+(r/3)**2)-1)).sum()
J=b.jac*sc;C=np.linalg.inv(J.T@J+np.eye(15)*1e-3)*np.outer(sc,sc);Lc=np.linalg.cholesky(C);rng=np.random.default_rng(sd);c=rho(res(p));ch=[];acc=0;k=0
while time.time()-t0<TM:
    q_=p+.6*(Lc@rng.normal(size=15))*(1 if rng.random()<.8 else .15);k+=1
    if (q_>lb).all() and (q_<ub).all():
        c2=rho(res(q_))
        if np.log(rng.random())<(c-c2)/2: p,c=q_,c2;acc+=1
    ch.append(np.r_[c,p])
    if k in(1500,3500,7000): X=np.array(ch[k//2:])[:,1:];C=np.cov(X.T)+1e-6*np.diag(sc**2);Lc=np.linalg.cholesky(C)
np.save(D+f'mc_{sd}.npy',np.array(ch));print('walk',k,'accepted %.2f'%(acc/k),'best',min(x[0] for x in ch).round(1),flush=True)
