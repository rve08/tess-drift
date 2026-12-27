from two_detect import *
from scipy.optimize import least_squares
from pathlib import Path
import sys
Ps=[1.7785316311850603,1.6962618560647118]
T0=[1738.486,1683.666]
F0=[[18.730,19.228,21.622,34.926,46.534,24.138,16.27,19.026],[6.348,5.116,3.940,19.818,6.072,30.566,22.268,23.42,17.288,4.006,2.048,6.682,5.606,3.798,4.608]]
def sector(tic,t,y,c,ep,p,s,wstart,expo,degree=2):
    q=(t-ep)/p
    n=np.rint(q)
    j=abs(q-n)<min(.14,wstart*3.1)
    x=q[j]-n[j];f=y[j]-1
    grid=x[:,None]+c/p*np.linspace(-.45,.45,10)
    X=np.column_stack([x**i for i in range(degree+1)])
    depth=np.percentile(f,80)-np.percentile(f,10)
    def fun(z):
        shape=np.exp(-np.log(2)*abs((grid-z[0])/z[1])**z[2]).mean(1)
        return X@z[4:]-z[3]*shape-f
    sig=max(.00005,mad(np.diff(f))/np.sqrt(2))
    b=least_squares(fun,[0,wstart,expo,depth,np.median(f),*([0.]*degree)],bounds=([-.03,.55*wstart,1.35,0,*([-2.]*(degree+1))],[.03,1.6*wstart,12,.5,*([2.]*(degree+1))]),loss='soft_l1',f_scale=sig*1.7,x_scale='jac')
    delta,w,beta,h=b.x[:4]
    cov=np.linalg.pinv(b.jac.T@b.jac)
    infl=(b.jac@cov[:,0])*b.fun
    ix=np.unique(n[j],return_inverse=True)[1]
    err=p*D*max(np.linalg.norm(np.bincount(ix,weights=infl)),np.sqrt(cov[0,0])*max(sig,mad(b.fun)))
    wt=b.jac[:,0]**2
    return np.array([delta*p*D,err,h,w,beta,np.average(n[j],weights=wt),mad(b.fun)])
def prep(tic,raw=False):
    a=ids.index(tic);p=Ps[a];t0=T0[a]
    F=np.array(F0[a])
    rows=[]
    for s,t,y,c in gather(tic,raw):
        X,r,ok=base(t,y,p,c)
        X,t,y=X[ok],t[ok],y[ok]
        u=t-t.mean()
        A=waves(t-2600,F)
        n=len(F)
        B=np.c_[A,A*u[:,None]]
        R=B-X@fit(X,B)
        b=fit(R,y-1)
        z=b[:n]+1j*b[n:2*n]
        dz=b[2*n:3*n]+1j*b[3*n:]
        r=y-1-X@fit(X,y-1)-R@b
        blocks=np.floor(u).astype(int)
        score=np.array([R[blocks==j].T@r[blocks==j] for j in np.unique(blocks)])
        H=np.linalg.pinv(R.T@R)@score.T
        err=np.linalg.norm(np.imag((H[:n]+1j*H[n:2*n])/z[:,None]),axis=1)/2/np.pi
        slopes=-np.imag(dz/z)/2/np.pi
        erate=np.linalg.norm(np.imag((H[2*n:3*n]+1j*H[3*n:])/z[:,None]),axis=1)/2/np.pi
        clean=y-B@b
        row=dict(tic=tic,s=s,t=t.mean(),cad=round(c*D),n=len(t),sd=mad(r))
        for k in range(n):
            for lab,vec in zip(['ph','err','amp','df','ef'],[np.angle(z)/2/np.pi,err,abs(z),slopes,erate]):row[lab+str(k)]=vec[k]
        for j,tag in enumerate('ps'):
            ep=t0+(.5 if not a else .503)*p*j
            res=sector(tic,t,clean,c,ep,p,s,[.021,.030][a],[2.65,5][a])
            for lab,value in zip(['delay','de','depth','w','expo','cycle','rms'],res):row[tag+lab]=value
        rows.append(row)
        np.savez(root/f'clean_{tic}_{s}_{int(raw)}.npz',t=t,y=y,clean=clean,c=c)
        print(s,*['%.5f'%row[k] for k in ('ph0','df0','err0')],np.round([row[k] for k in ('pdelay','pde','sdelay','sde')],1),flush=True)
    save('two_'+tic+('_raw' if raw else '')+'.csv',rows)
if __name__=='__main__':
    for tic in ids:prep(tic,'raw' in sys.argv)
