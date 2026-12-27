from two_extract import *
from itertools import product
def get(a,raw=False):
    return np.genfromtxt('two_'+ids[a]+('_raw' if raw else '')+'.csv',names=True,delimiter=',')
def timing(z,which='p'):
    y=z['pdelay']
    s=z['sdelay']
    err=np.hypot(z['pde'],12)
    if which=='s':y,err=s,np.hypot(z['sde'],12)
    if which=='both':y,err=(y+s)/2,np.hypot(err,z['sde'])/2
    return y,err
def line(t,y,e):
    X=np.c_[np.ones(len(t)),t-t.mean()]
    return y-X@(np.linalg.pinv(X/e[:,None])@(y/e))
def solve(a,z,i,which='p',ph=None,freq=None,omit=None,rangeN=6,show=False):
    f=F0[a][i] if freq is None else freq
    t=z['t']-2600
    e,ee=timing(z,which)
    u=ph if ph is not None else z['ph'+str(i)]
    runs=np.cumsum(np.r_[False,np.diff(t)>(140 if a==0 else 100)])
    ok=np.ones(len(t),bool) if omit==None else runs!=omit
    p=np.hstack([np.unwrap(u[runs==k]*2*np.pi)/2/np.pi for k in np.unique(runs)])
    counts=np.array([(0,*j) for j in product(range(-rangeN,rangeN+1),repeat=int(max(runs)))])
    if omit!=None:
        counts=counts[counts[:,omit if omit else 1]==0]
    Y=(p+counts[:,runs])*D/f
    err=np.hypot(z['err'+str(i)]*D/f,15 if not a else 40)
    sig=np.hypot(err,2*ee)
    X=np.c_[np.ones(len(t)),t,e]
    def regress(fixed=None):
        Z=X if fixed is None else X[:,:2]
        x=Z[ok]/sig[ok,None]
        y=(Y if fixed is None else Y-fixed*e)[:,ok]/sig[ok]
        beta=y@np.linalg.pinv(x).T
        chi=np.sum((y-beta@x.T)**2,axis=1)
        return beta,chi,np.linalg.inv(x.T@x)
    b,c,V=regress()
    j=c.argmin()
    k=b[j,2]
    truef=f*(1-b[j,1]/D)
    inf=max(1,c[j]/(ok.sum()-3))
    errk=np.sqrt(V[2,2]*inf)
    delta=lambda x:(x-c[j])/inf
    pos=delta(min(c[b[:,2]>=0],default=np.inf))
    null=delta(regress(0)[1].min())
    tied=delta(regress(1)[1].min())
    rival=c.argsort()[1]
    alldelay=Y[j]-X[:,:2]@b[j,:2]
    drops=[]
    for group in np.unique(runs):
        sel=(runs!=group)&ok
        drops.append((np.linalg.pinv(X[sel]/sig[sel,None])@(Y[j,sel]/sig[sel]))[2])
    if show:
        print('runs',runs,counts[j],'fixed drops',np.round(drops,3))
        print('e / pulse / residual / sig',np.round(np.c_[line(t,e,sig),line(t,alldelay,sig),alldelay-k*e,sig],1))
    return dict(tic=ids[a],mode=i,freq=truef,k=k,err=errk,chi=c[j],dof=ok.sum()-3,positive=pos,null=null,tied=tied,alt=delta(c[rival]),alt_k=b[rival,2],wraps=' '.join(map(str,counts[j])),lo=min(drops),hi=max(drops),rms=np.std(alldelay-k*e)),np.c_[z['s'],z['t'],line(t,e,sig),ee,line(t,alldelay,sig),alldelay-k*e,sig,counts[j,runs]]
def brief(r):
    print(r['mode'],*[round(float(r[k]),5 if k=='freq' else 3) for k in ['freq','k','err','chi','positive','null','tied','alt','alt_k','lo','hi','rms']])
if __name__=='__main__':
    out=[]
    for a in range(2):
        z=get(a)
        for i in range(len(F0[a])):
            r,data=solve(a,z,i,show=i==0)
            if i==0:np.savetxt('two_clock_'+ids[a]+'.csv',data,delimiter=',',header='sector,btjd,eclipse_s,eclipse_err_s,pulse_s,resid_s,adopted_err_s,cycles',comments='')
            brief(r);out.append(r)
        for k in ['s','both']:brief(solve(a,z,0,k)[0])
    save('two_alias.csv',out)
