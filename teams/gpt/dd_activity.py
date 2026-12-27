from dd_checks import *
from scipy.optimize import minimize_scalar
u=u+5197.5
print('RV',np.round(np.c_[u,rv,er,fac,rv+12*fac-16],2))
def freq(time,data,design,per,weight):
    def fit(pp):
        arg=2*np.pi*(time-9000)/pp
        M=np.c_[design,np.cos(arg),np.sin(arg)]
        z=np.linalg.lstsq(M*weight[:,None],data*weight,rcond=None)[0]
        return np.sum(((M@z-data)*weight)**2),z
    vals=[fit(p) for p in per]
    return np.array([s[0] for s in vals]),np.array([s[1] for s in vals])
grid=np.arange(32,42,.002)
for s in [h,h&(t<9400),h&(t>9400)]:
    score,z=freq(t[s],y[s],np.ones(sum(s)),grid,np.ones(sum(s)))
    j=np.argmin(score)
    print('phot',grid[j],z[j],z[np.argmin(abs(grid-36.57))])
for m in [1,2,.5]:
    score,z=freq(u,rv,np.c_[np.ones(len(u)),fac],grid*m,1/np.hypot(er,5))
    j=np.argmin(score)
    l=np.argmin(abs(grid-36.57))
    print('RV',grid[j]*m,score[j],z[j],score[l],z[l])
# preserve local changes by subtracting out-of-fade fit with one sine per 1.6 yr season
orig=y.copy()
for j in range(7):
    m0=(k==j)&h
    a=2*np.pi*t/36.57
    M=np.c_[np.ones(len(y)),np.sin(a),np.cos(a)]
    z=np.linalg.lstsq(M[m0],y[m0],rcond=None)[0]
    y[k==j]/=M[k==j]@z
print('activity check',refit(k>=0))
y[:]=orig
for mask in [abs(u-7567.5)>.5,abs(u-7567.54)>.02,np.ones(len(u),bool)]:
    w=1/np.hypot(er[mask],5)
    M=np.c_[np.ones(sum(mask)),fac[mask]]
    resid=least_squares(lambda p:(M@p-rv[mask])*w,[15,-15],loss='soft_l1')
    s0=np.sum(((M@np.linalg.lstsq(M*w[:,None],rv[mask]*w,rcond=None)[0]-rv[mask])*w)**2)
    s1,z=freq(u[mask],rv[mask],M,[36.56,73.12,73.532],w)
    print(sum(mask),resid.x,s0,s0-s1,z)
