from d3_light import *
from scipy.optimize import brentq,least_squares
tau=2*np.pi
nss={t:next(r for r in d.read(R/'nss_two_body_orbit.csv') if r['source_id']==sid[t]) for t in sid}
def orbit(t):
    g=nss[t]
    p,e,T,w,i,aa,px=[float(g[k]) for k in ('period','eccentricity','t_periastron','arg_periastron','inclination','semi_major_axis','parallax')]
    return np.array([p*(1-1.550519768e-8),e,Time(2457936.875+T,format='jd',scale='tcb').tdb.jd-2457000,np.radians(w),np.radians(i),aa/px])
def shapes(x,o,pin):
    p,e,T,w,i,a=o
    m=(tau*(x-T)/p+np.pi)%tau-np.pi
    E=m.copy()
    for j in range(10):E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    v=np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
    L=a*499.004784*np.sin(i)*((np.cos(E)-e)*np.sin(w)+np.sin(E)*np.sqrt(1-e*e)*np.cos(w))
    rv=a*np.sin(i)*tau*149597870.7/(p*D*np.sqrt(1-e*e))*(np.cos(v+w)+e*np.cos(w))
    dyn=.75/np.pi*pin**2/p*D/(1-e*e)**1.5
    M=dyn*(v-m+e*np.sin(v))
    S=dyn*(np.exp(2j*v)+e*(np.exp(1j*v)+np.exp(3j*v)/3))
    return L,rv,M,S
def mass(o,mb,r=1.):
    p,e,T,w,i,a=o
    return brentq(lambda m:m**3/(mb+m)**2-(a*abs(r))**3/(p/365.25)**2,0,100)
mb={'265613590':1.7,'55253556':2.,'244685313':2.4}
def frac(t,o,r=1.):
    m=mass(o,mb[t],r)
    return m/(m+mb[t])
def sample(t,raw=False,which='ps',drop=0,split=False):
    a=d.read('d3_'+('sap' if raw else 'main')+'.csv')
    z=np.array([[float(r[j]) for j in ['btjd','late','err','sector']]+[r['type']=='s'] for r in a if r['tic']==t and r['type'] in which and int(r['sector'])!=drop])
    x,y,s,sec,k=z.T
    X=[x*0+1,(x-2700)/1000]
    if which=='ps':X+=[k]
    if split:X+=[k*(x-2700)/1000]
    C=np.diag(s*s)
    for h in np.unique(sec):
        # empirical excess noise within sector; retain a common timing floor
        u=sec==h
        C+=np.outer(u,u)*25
    W=np.linalg.inv(np.linalg.cholesky(C))
    B=W@np.array(X).T
    H=W-B@np.linalg.pinv(B)@W
    return x,y,s,sec,k,H
def fit(t,z,o=None,q=None,tilt=0,ang=0):
    x,y,s,sec,k,H=z
    if o is None:o=orbit(t)
    if q is None:q=frac(t,o)
    g,_,M,S=shapes(x,o,init(t)[0])
    grav=q*((2/3-tilt)*M+tilt*.5*(S*np.exp(2j*ang)).imag)
    b=H@(y-grav);u=H@g
    r=b@u/(u@u)
    residual=b-r*u
    chi=residual@residual
    err=1/np.linalg.norm(u)*np.sqrt(max(1,chi/(len(x)-4)))
    beta=np.linalg.lstsq(np.c_[np.ones(len(x)),(x-2700)/1000,k],y-r*g-grav,rcond=None)[0]
    return np.array([r,err,chi,np.linalg.norm(H@y)**2,grav.ptp() if hasattr(grav,'ptp') else np.ptp(grav),beta[1]])
def rvfit(t,o,z):
    a=d.read(R/(t+'_rv.csv'))
    data=[r for r in a if r['rv_validity_flag']=='true']
    x,y,s=np.array([[float(r[j]) for j in ['obs_time_rv','radial_velocity','radial_velocity_error']] for r in data]).T
    x=Time(x+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    P,T=init(t)
    P*=1+fit(t,z,o)[5]/(D*1000)
    _,vr,_,_=shapes(x,o,P)
    th=tau*(x-T)/P
    X=np.c_[x*0+1,np.cos(th),np.sin(th),vr]
    print('rv',len(y),'sb2',sum(r['rv_assumed_sb2']=='true' for r in data),'span',np.ptp(y).round(2),'P',P)
    for harmon in [False,True]:
        if harmon:X=np.c_[X,np.cos(2*th),np.sin(2*th)]
        sig=np.hypot(s,1)
        def reg(ok):
            A=(X/sig[:,None])[ok];b=(y/sig)[ok]
            c=least_squares(lambda c:A@c-b,np.linalg.lstsq(A,b,rcond=None)[0],loss='soft_l1',f_scale=2).x
            return c,(y-X@c)
        c,r=reg(x==x)
        n=len(r)
        jk=np.array([reg(np.arange(n)!=l)[0] for l in range(n)])
        err=jk.std(0)*np.sqrt(n-1)
        print('rvfit',c.round(3),err.round(3),'K1',np.hypot(*c[1:3]).round(2),'rms',np.std(r).round(2),'rejected?',sum(abs(r)>4*sig))
if __name__=='__main__':
    for t in sid:
        o=orbit(t)
        z=sample(t)
        print(t,'A',o[-1]*499*np.sin(o[4]),'m',[round(mass(o,h),3) for h in [1.4,1.8,2.2,2.6,3.]])
        for name,val in [('no',fit(t,z,q=0)),('flat',fit(t,z)),('sap',fit(t,sample(t,True))),('p',fit(t,sample(t,which='p'))),('s',fit(t,sample(t,which='s'))),('split',fit(t,sample(t,split=True)))]:
            print(name,val.round(4))
        print('drop',[(int(h),round(float(fit(t,sample(t,drop=h))[0]),3)) for h in np.unique(z[3])])
        rvfit(t,o,z)
