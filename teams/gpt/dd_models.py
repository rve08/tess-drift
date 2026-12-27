import numpy as np
from scipy.optimize import least_squares
from scipy.special import ndtr
from astropy.time import Time
T,P=np.loadtxt('dd_box.txt')
t,y,err,b=np.loadtxt('dd_night.csv',delimiter=',').T
k=np.rint((t-T)/P)
d=t-T-P*k
floor=1.4826*np.median(abs(y[abs(d)>30]-np.median(y[abs(d)>30])))
sig=np.hypot(err,floor)
X,W=np.polynomial.legendre.leggauss(100)
H=np.sqrt(1-X*X)
def ellipse(x,a,h,impact,r):
    # integrate common vertical segments of star and projected ellipse
    u=(x[:,None]+X*r)/a
    z=h*np.sqrt(np.maximum(0,1-u*u))
    return np.maximum(0,np.minimum(H*r,impact+z)-np.maximum(-H*r,impact-z))@W/(np.pi*r)
def model(name,p):
    dt,dp,level,depth,*q=p
    x=d-dt-(k-3)*dp
    if name.startswith('outer'):
        # static strip along y in sky, Kepler x scaled to local velocity, both crossings
        e=.331438;w=np.deg2rad(130.356)
        v=np.pi*1.5-w
        ec=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(v/2))
        m=ec-e*np.sin(ec)+2*np.pi*x/(P+dp)
        E=m.copy()
        for _ in range(6):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
        x=((np.cos(E)-e)*np.cos(w)-np.sin(E)*np.sqrt(1-e*e)*np.sin(w))*(P+dp)*np.sqrt(1-e*e)/(2*np.pi*(1+e*np.cos(v)))
    ans=np.full(len(t),level)
    j=abs(x)<(200 if name.startswith('tail') else 65)
    a=x[j]
    if name=='star':s=ellipse(a,q[0],q[0],q[1],1.15)
    elif name=='giant':s=ellipse(a,q[0],q[0],q[1],q[2])
    elif name=='disc':s=ellipse(a,*q,1.15)
    elif name.startswith('tail'):
        sd,tau=q[:2]
        u=(a if name.endswith('+') else -a)/sd
        v=sd/tau
        s=np.exp(np.clip(v*(v*.5-u),-500,500))*ndtr(u-v)
        if len(q)==3:s=-np.expm1(-q[2]*s)
    else:
        width,blur=q
        s=ndtr((a+width)/blur)-ndtr((a-width)/blur)
    ans[j]-=s*depth
    return ans
def fit(name,want=True):
    lo=[-6,-1.3,.9,.05];hi=[6,1.3,1.1,1]
    starts=[[0,0,1,.36]]
    if name=='disc':
        lo+=[5,.1,0];hi+=[24,12,14]
        starts=[[0,0,1,v]+q for v,q in [(.9,[14,.38,.1]),(.6,[14,1,.65]),(.9,[16,3,3.2]),(.5,[14,6,5.5]),(.4,[13,6,1])]]
    elif name in ['star','giant']:
        lo+=[.1,0];hi+=[30,34]
        starts=[[0,0,1,.35,a,b] for a,b in [(12,.1),(16,10),(25,22),(8,1)]]
        if name=='giant':
            lo+=[.2];hi+=[30]
            starts=[s+[v] for s in starts for v in [3,11]]
    elif name.startswith('tail'):
        lo[0]=-22;hi[0]=22;lo+=[.5,.4];hi+=[16,65]
        sat='sat' in name
        if sat:lo+=[.1];hi+=[500]
        starts=[[-6 if name.endswith('+') else 6,0,1,.4 if sat else .95,6,z]+([tau] if sat else []) for z in [4,10,20] for tau in ([8,100] if sat else [1])]
    else:
        lo+=[4,.25];hi+=[25,15];starts[0]+=[12,2]
    def run(start,mask):
        return least_squares(lambda p:((model(name,p)-y)/sig)[mask],start,bounds=(lo,hi),max_nfev=240,ftol=1e-8,diff_step=1e-5)
    fits=[run(s,np.ones(len(y),bool)) for s in starts]
    f=min(fits,key=lambda z:z.cost)
    p=f.x
    delta=(model(name,p)-y)/sig
    print(name,len(p),'chi,bic,near_chi',np.round([2*f.cost,2*f.cost+len(p)*np.log(len(t)),np.sum(delta[abs(d)<30]**2)],2),np.round(p,5),flush=True)
    if want:
        cov=np.linalg.pinv(f.jac.T@f.jac)
        e=np.array([1.,4])
        print('formal errors',np.sqrt(np.diag(cov)[:2]),np.sqrt(e@cov[:2,:2]@e))
        out=[]
        for i in range(7):
            h=run(p,k!=i)
            a,b=h.x[:2]
            out.append([i,a,P+b,T+7*P+a+4*b])
        print('omit',np.round(out,4).tolist(), 'next',Time(T+7*P+p[0]+4*p[1]+2450000,format='jd').iso)
    return p
if __name__=='__main__':
    print('floor',floor,'flat chi',np.sum(((y-1)/sig)**2))
    names=['strip','outer','star','giant','disc','tail+','tail-','tailsat+','tailsat-']
    fits={n:fit(n,n in ('strip','disc')) for n in names}
    np.savez('dd_fits.npz',**fits)
    for name in ['strip','disc','star','tailsat+']:
        p=fits[name]
        print(name,'peak depth',p[2]-min(model(name,p)),'fwhm approx')
        for i in range(7):
            w=(k==i)&(abs(d)<10)
            print(i,sum(w),np.mean(y[w]-model(name,p)[w]).round(4))
