from bv_gaia import *
from bv_time import P,T,D
tau=np.pi*2
def shape(t,p,e,m,w):
    M=tau*(t-1000)/p+m
    E=M.copy()
    for _ in range(9):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=np.cos(E)-e;z=np.sqrt(1-e*e)*np.sin(E)
    U=x*np.cos(w)-z*np.sin(w)
    V=x*np.sin(w)+z*np.cos(w)
    return U,V,np.sqrt(1-e**2)*(-np.sin(E)*np.sin(w)+np.sqrt(1-e*e)*np.cos(E)*np.cos(w))/(1-e*np.cos(E))
def binary(t,p=P,n=2):
    a=tau*(t-T)/p
    return np.stack([np.ones(len(t))]+[f(j*a) for j in range(1,n+1) for f in [np.sin,np.cos]],axis=1)
def prof(t,y,s,p=P,n=2):
    X=binary(t,p,n)
    def fit(q,full=False):
        A=np.c_[X,shape(t,*q)[2]]
        c=np.linalg.lstsq(A/s[:,None],y/s,rcond=None)[0]
        if full:return c,y-A@c
        return (y-A@c)/s
    return fit
def refine(t,y,s,guess,p=P,n=2):
    fun=prof(t,y,s,p,n)
    P0=guess[0]
    h=least_squares(fun,guess,bounds=([P0*.90,0,-20,-20],[P0*1.1,.89,20,20]),max_nfev=150)
    c,r=fun(h.x,True)
    if c[-1]<0:c[-1]*=-1;h.x[3]+=np.pi
    h.x[2:]%=tau
    return np.dot(r/s,r/s),h.x,c,r
def search(t,y,s,p=P,n=2,slow=True):
    X=binary(t,p,n)
    a=X/s[:,None];H=np.eye(len(t))-a@np.linalg.pinv(a)
    F=np.linspace(1/1500,1/30,500)
    g=tau*np.outer(F,t-1000)
    A=np.stack([fn(j*g) for j in [1,2] for fn in (np.sin,np.cos)],axis=2)/s[None,:,None]
    A=H@A
    B=np.linalg.qr(A)[0]
    u=H@(y/s)
    score=np.sum((B.transpose(0,2,1)@u)**2,axis=1)
    rng=np.random.default_rng(633)
    z=H@np.array([rng.permutation(u) for _ in range(1000)]).T
    trial=np.max(np.sum((B.transpose(0,2,1)@z)**2,axis=1),axis=0)/np.sum(z*z,axis=0)
    idx=find_peaks(score,distance=4)[0]
    idx=idx[np.argsort(-score[idx])[:10]]
    print('top periods',np.round(1/F[idx[:6]],2),'fraction',round(score.max()/(u@u),3),'shuffle',sum(trial>=score.max()/(u@u)))
    sols=[]
    for j in idx[:(8 if slow else 1)]:
        par=np.linalg.lstsq(A[j],u,rcond=None)[0]
        ph=np.arctan2(-par[0],par[1]);m=np.arctan2(-par[2],par[3])-ph
        sols.append(refine(t,y,s,[1/F[j],.35,m,ph-m],p,n))
    return sorted(sols,key=lambda r:r[0])
if __name__=='__main__':
    t,y,s,b,g=rv();s=np.hypot(s,2)
    print('visits',len(t),'span',np.ptp(t),'sigma',np.percentile(s,[0,50,100]))
    print('rv limits',np.percentile(y,[0,50,100]))
    for n in [1,2]:
        A=binary(t,P,n)/s[:,None];c=np.linalg.lstsq(A,y/s,rcond=None)[0]
        print('binary',c,'chi',np.sum((A@c-y/s)**2))
        sols=search(t,y,s,n=n)
        for chi,q,c,r in sols[:3]:print('chi',round(chi,2),q.round(4),c.round(2),'rms',round(r.std(),2))
    chi,q,c,r=sols[0]
    np.savetxt('bv_orbit.txt',q)
    np.savetxt('bv_vel.csv',np.c_[t,y,s,b,g,r],delimiter=',',header='btjd,rv,sigma,broad,mag,residual')
    jk=[]
    for i in range(len(t)):
        ok=np.arange(len(t))!=i
        chi2,z,v,res=refine(t[ok],y[ok],s[ok],q)
        jk.append(np.r_[z,v])
    print('JK',np.round(np.std(jk,axis=0)*np.sqrt(len(t)-1),4))
    print('drop P',np.ptp(np.array(jk)[:,0]))
    print('corr broad',np.corrcoef(y,b)[0,1])
