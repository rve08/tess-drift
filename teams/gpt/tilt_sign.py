from tilt_pos import *
from tilt_rv import load
from scipy.optimize import least_squares
a=raw();X,S,dt,y,err,Q=make(a)
phi=dt*2*np.pi/Q
phot=load('tilt_phot')
t,m=np.array([[float(r[k]) for k in ['g_obs_time','g_mag']] for r in phot if r['g_obs_time'] and r['g_mag']]).T
t=tdb(t)
loss=1-10**(-.4*(m-np.median(m)))
d=[]
for j in range(len(a)):
    i=(abs(t-a[j,0])<.01)&(abs(loss)<.25)
    d.append(np.median(loss[i]) if i.any() else 0)
d=np.array(d)
d[abs(d)<.01]=0
d[(abs(np.sin(phi))>.32)]=0
# component above unity implies photocentre moving opposite to eclipsing binary
E,N=outer(a[:,0])[2:4]
f=(E*S[:,0]+N*S[:,1])*d/(1-d)
print('dip shifts under reverse node')
for j in np.flatnonzero(d>.01):print(round(a[j,0],3),round(d[j],3),round(2*f[j],3))
for j in [a[:,0]>-5000,abs(d)<.01]:
    M=np.c_[X,S*np.sin(phi[:,None])]/err[:,None]
    u=y/err
    b=np.linalg.lstsq(M[j],u[j],rcond=None)[0]
    print('n',sum(j),'PA',np.degrees(np.arctan2(*b[-2:]))%360,'RMS',np.std((u-M@b)*err))
    if j.all():
        H=np.c_[M,f/err]
        b=np.linalg.lstsq(H,u,rcond=None)[0]
        print('beta',b[-1],'error',np.sqrt(np.linalg.inv(H.T@H)[-1,-1]*np.sum((u-H@b)**2)/(len(y)-H.shape[1])))
        for val in [0,2]:
            r=u-val*f/err
            print('fixed',val,'RMS',np.std((r-M@np.linalg.lstsq(M,r,rcond=None)[0])*err))
t,ph,v,w,scale,r=np.loadtxt('tilt_rvfit.csv',delimiter=',').T
ep,Q,lag=eclipse_clock()
def rvfit(q):
    g,A,K,dP,ec,es=q
    e=np.hypot(ec,es);omega=np.arctan2(es,ec)
    def angle(f):return 2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2))
    E0=angle(np.pi/2-omega)
    M=2*np.pi*(t-ep-lag*outer(t)[-1])/(Q+dP)+E0-e*np.sin(E0)
    E=M.copy()
    for _ in range(6):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return g+A*scale+K*(np.cos(nu+omega)+ec)-v
q=least_squares(rvfit,[3.,1.,60.,0.,.02,0.],x_scale='jac')
print('RV Kepler gamma outerAU K dP ec es',q.x,'rms',np.std(q.fun),'errors',np.sqrt(np.diag(np.linalg.inv(q.jac.T@q.jac))*2*q.cost/(len(t)-6)))
s,b,n,t,*_=np.loadtxt('tilt_times.csv',delimiter=',').T
shift=((t-n*Q).reshape(-1,2)@[-1,1])
print('secondary offset',shift,'ec',np.pi*shift/(2*Q))
