from tilt_pos import *
from scipy.optimize import least_squares
a=raw();rng=np.random.default_rng(400)
X,S,dt,y,err,Q=make(a)
def solve(tau):
    A=np.c_[X,S*np.sin(tau[:,None])]/err[:,None]
    return np.linalg.lstsq(A,y/err,rcond=None)[0]
phi=dt*2*np.pi/Q
M=np.c_[X,S*np.sin(phi[:,None])]/err[:,None]
groups=np.cumsum(np.r_[True,np.diff(a[:,0])>1])-1
m=max(groups)+1
draws=[]
for i in range(3000):
    mask=np.bincount(rng.integers(0,m,m),minlength=m)[groups]
    b=np.linalg.lstsq(M*mask[:,None]**.5,y/err*mask**.5,rcond=None)[0]
    pa=np.degrees(np.arctan2(b[9],b[10]))%360
    inc=rng.normal(48.29,1.31);node=rng.normal(119.65,1.40)
    def mutual(j):
        return np.degrees(np.arccos(np.cos(np.radians(inc))*np.cos(np.radians(j))+np.sin(np.radians(inc))*np.sin(np.radians(j))*np.cos(np.radians(pa-180-node))))
    draws.append([pa,np.hypot(*b[9:]),mutual(rng.normal(88.061,1.03)),mutual(rng.normal(91.939,1.03))])
print('blocks',m,'16,50,84, 2.5/97.5',np.percentile(draws,[16,50,84,2.5,97.5],axis=0))
t,ph,v,w,scale,r=np.loadtxt('tilt_rvfit.csv',delimiter=',').T
ep,Q,lag=eclipse_clock()
def fit(sign=0):
    def residual(q):
        g,A,K,sh,dq=q
        ang=(t-ep-lag*outer(t)[-1])*(2*np.pi/(Q+dq))+sh
        return g+A*scale-K*np.sin(ang)-v
    f=least_squares(residual,[3.,1.,60.,0.,0.],x_scale='jac',bounds=([-100,-10,-150,-.4,-.00015],[100,10,150,.4,.00015]))
    print('RV free offset and P',f.x,'P',Q+f.x[-1],'scatter',np.std(f.fun))
    print('errors',np.sqrt(np.diag(np.linalg.inv(f.jac.T@f.jac))*2*f.cost/(len(t)-5)))
    b=solve(dt*2*np.pi/(Q+f.x[-1])+f.x[-2])
    print('RV aligned inner',b[-2:],np.degrees(np.arctan2(*b[-2:]))%360)
fit()
for j in [1,-1]:
    A=np.c_[np.ones(len(t)),np.sin(2*np.pi*ph),np.cos(2*np.pi*ph)]
    z=v-j*scale*6.735/6.319
    print('outer branch',j,'scatter',np.std(z-A@np.linalg.lstsq(A,z,rcond=None)[0]))
print('single lined mass function',1.03615e-7*59.95**3*Q)
def knots():
    s,b,n,t,*_=np.loadtxt('tilt_times.csv',delimiter=',').T
    for omit in np.unique(s):
        j=(b==0)&(s!=omit)
        print('drop sector',omit,np.linalg.lstsq(np.c_[np.ones(len(t)),n,outer(t)[-1]][j],(t-n*p)[j]*86400,rcond=None)[0][-1])
knots()
