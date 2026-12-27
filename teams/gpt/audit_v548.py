from audit_match import *
from v548_modes import F,waves,P,t0,D,fit
from scipy.optimize import minimize_scalar
import itertools
a,b=load()
def measure(repair):
    data=[]
    for s in extras['165310952']:
        p=b['165310952',s,'qlp']
        z=d.fits.getdata(p,1)
        t=z['TIME'].astype(float)
        if repair and s in (14,83):t=fix(p,s)[1]
        y=z['SAP_FLUX'].astype(float)
        ok=(z['QUALITY']==0)&np.isfinite(t+y)
        t,y=t[ok],y[ok]/np.nanmedian(y[ok])-1
        H=np.arange(1,min(60,int(.47*P/np.median(np.diff(t))))+1)
        x=(t-t.mean())/14
        A=np.c_[waves((t-t0)/P,H),waves(t-2700,F),np.vander(x,4),np.maximum(0,x[:,None]-np.arange(-.85,.89,.16))**3]
        keep=np.ones(len(t),bool)
        for _ in range(4):
            beta=fit(A[keep],y[keep])
            r=y-A@beta
            keep=abs(r)<7*1.48*np.median(abs(r))
        q=beta[2*len(H):]
        pulse=np.angle(q[0]+1j*q[len(F)])/(2*np.pi)
        # Match orbital harmonics of each sector to a single high cadence sector.
        data.append((s,t.mean(),pulse,beta[:len(H)]+1j*beta[len(H):2*len(H)],np.median(np.diff(t))))
    ref=data[-2][3]
    obs=[]
    for s,u,v,h,ex in data:
        n=np.arange(1,min(36,len(h))+1)
        model=ref[:len(n)]*np.sinc(n*ex/P)
        def obj(delay):return -np.vdot(h[:len(n)],model*np.exp(2j*np.pi*n*delay/D/P)).real
        e=minimize_scalar(obj,bounds=(-3000,3000),method='bounded').x
        obs.append((s,u,v,e))
    return np.array(obs)
for repair in [False,True]:
    z=measure(repair)
    np.savetxt(f'audit_v548_{repair}.csv',z,delimiter=',',header='sector,btjd,phase,eclipse_s')
    for drop in [[],[14,16],[14,83]]:
        use=~np.isin(z[:,0],drop)
        s,u,p,e=z[use].T
        run=np.searchsorted([2100,3000,3450],u)
        v=np.unique(run)
        w=np.array([np.unwrap(p[run==i]*2*np.pi)[j]/(2*np.pi) for i in v for j in range(sum(run==i))])
        X=np.c_[u*0+1,u-2700,e]
        Y=(v[0]*0+np.array([(0,*q) for q in itertools.product(range(-7,8),repeat=len(v)-1)])[:,np.searchsorted(v,run)]+w)*D/F[0]
        c=Y@np.linalg.pinv(X).T
        r=np.sum((Y-c@X.T)**2,axis=1)
        i=r.argmin()
        print(repair,drop,'slope',c[i,2],np.sqrt(np.linalg.inv(X.T@X)[2,2]*r[i]/(len(s)-3)),'rms',np.sqrt(r[i]/len(s)),'e',e.round())
