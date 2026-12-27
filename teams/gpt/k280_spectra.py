from k280_light import *
import zipfile,io
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.stats import pearsonr
z=zipfile.ZipFile(root/'EPOCH_SPECTRUM_RVS.csv')
data={r['transit_id']:r for r in read('EPOCH_PARAMETERS_RVS_SINGLE')}
spectra=[]
for fn in z.namelist():
    f=z.read(fn)
    tid=f.splitlines()[1].decode().split(',')[2]
    r=data[tid]
    a=np.genfromtxt(io.BytesIO(f),delimiter=',',skip_header=1,usecols=(3,4,5))
    spectra.append((float(r['obs_time_rv']),float(r['radial_velocity']),a))
spectra.sort()
t=bt(np.array([x[0] for x in spectra]))
rv=np.array([x[1] for x in spectra])
w=spectra[0][2][:,0]
f=np.array([x[2][:,1] for x in spectra])
err=np.array([x[2][:,2] for x in spectra])
# velocity from direct shifts of three deepest lines against a leave-one-out median
centres=[849.975,854.375,866.4]
mask=np.min(abs(w[:,None]-centres),axis=1)<.23
def shifts(i):
    template=np.nanmedian(np.delete(f,i,axis=0),axis=0)
    k=mask&np.isfinite(f[i]+err[i])&(err[i]>0)
    ok=np.isfinite(template)
    spline=CubicSpline(w[ok],gaussian_filter1d(template[ok],.65))
    def fun(x):return (spline(w[k]*(1-x[0]/299792.458))*x[1]+x[2]-f[i,k])/err[i,k]
    fit=least_squares(fun,[0,1,0],loss='soft_l1')
    return fit.x[0],np.sqrt(np.linalg.pinv(fit.jac.T@fit.jac)[0,0])
vel,sig=np.array([shifts(i) for i in range(len(t))]).T
ang=phase(t)*tau
d=m.detail(q0)
v=geo(t,q0)[1]
orbit=d['K']*np.sqrt(1-q0[1]**2)*v
print('raw spectrum vs pipeline',pearsonr(vel,rv),'scatter',np.std(vel-rv),np.median(sig))
for y,e in [(vel,sig),(rv,m.V.s)]:
    A=Series(t,y,e,np.ones((len(t),1)))
    print('constant',A.r@A.r,'orbit',A.trend(orbit),'inner added',A.trend(np.c_[orbit,np.cos(ang),np.sin(ang)]))
np.savetxt('k280_lines.csv',np.c_[t,rv,vel,sig,orbit,ang/tau],delimiter=',',header='btjd,rv,relative_lines,error,outer_prediction,phase',comments='')
# Estimate the sensitivity to displaced secondary line cores with a Gaussian
# model of the strong lines after projecting a static spectrum out in the
# bright-star frame. Positive depths measured relative to the total continuum.
grid=np.arange(-200,201,8.)
def profile(i):
    coord=(w[:,None]/centres-1)*299792.458
    return np.mean([np.interp(grid+orbit[i]-np.median(orbit),x,f[i]) for x in coord.T],axis=0)
B=np.array([profile(i) for i in range(len(t))])
B-=np.nanmean(B,axis=0)
B=np.nan_to_num(B)
def filt(k):
    u=-orbit*(1+d['aEB']/d['a3'])+k*np.sin(ang)
    H=-np.exp(-.5*((grid[None,:]-u[:,None])/22)**2)
    H-=H.mean(axis=0)
    H-=H.mean(axis=1)[:,None]
    return H
def detect(k):
    H=filt(k)
    x=np.sum(H*B,axis=1)
    g=np.sum(H*H,axis=1)
    depth=x.sum()/g.sum()
    return depth,np.linalg.norm(x-g*depth)/g.sum()
K=np.r_[-155:-39:5,40:156:5]
A=np.array([detect(k) for k in K])
j=np.argmax(A[:,0]/A[:,1])
print('max k, depth, SE, median SE',K[j],A[j],np.median(A[:,1]))
print('near 100',[(k,detect(k)) for k in [-120,-80,80,120]])
np.savetxt('k280_secondary.csv',np.c_[K,A],delimiter=',',header='K,depth,err',comments='')
