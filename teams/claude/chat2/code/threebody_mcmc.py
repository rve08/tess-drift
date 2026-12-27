import sys;sys.path.insert(0,'/home/claude/rv/tri');seed=int(sys.argv[1]);TM=float(sys.argv[2]);import lc,time,numpy as np
A=np.load('lc_0.npy');A=A[np.argsort(A[:,0])];A=[a for a in A if a[0]<2380];a=A[seed%2] if A[0][1]!=A[1][1] else A[0];lc.MIR=a[1];p=a[2:].copy()
o=lc.res(p,True);lc.PK=np.abs(o['pos'])<5;print('mirror',lc.MIR,'visits kept',lc.PK.sum(),flush=True)
from scipy.optimize import least_squares
r=least_squares(lc.res,p,x_scale=lc.sc,bounds=(lc.lb,lc.ub),max_nfev=25,diff_step=1e-7);p=r.x;c=2*r.cost;print('chi2',c,flush=True)
J=np.zeros((len(r.fun),25));h=lc.sc*1e-4
for k in range(25):
    a1=p.copy();a1[k]+=h[k];a2=p.copy();a2[k]-=h[k];J[:,k]=(lc.res(a1)-lc.res(a2))/(2*h[k])
Js=J*lc.sc;H=Js.T@Js;C=np.linalg.inv(H+1e-9*np.eye(25)*np.diag(H).max()*0+np.eye(25)*1e-3);Cv=C*np.outer(lc.sc,lc.sc);L=np.linalg.cholesky(Cv);rng=np.random.default_rng(seed);ch=[];T0=time.time();n=acc=0;sc=2.38/5
while time.time()-T0<TM:
    q=p+sc*(L@rng.normal(size=25))*(1 if rng.random()<.9 else .1);n+=1
    if np.all(q>lc.lb)&np.all(q<lc.ub):
        d=(lc.res(q)**2).sum()
        if np.log(rng.random())<(c-d)/2: p,c=q,d;acc+=1
    ch.append(np.r_[c,p])
    if n in(1500,4000,8000):
        X=np.array(ch[n//2:])[:,1:];Cv=np.cov(X.T)+1e-4*Cv;L=np.linalg.cholesky(Cv);print(n,'accept %.2f'%(acc/n),'chi2 %.1f'%c,flush=True)
    if n%500==0: np.save(f'mc_{seed}.npy',np.array(ch))
print('done',n,acc/n)
