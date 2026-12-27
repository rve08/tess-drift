from bv_rv import *
import ctypes as ct,sys
from scipy.optimize import least_squares
from pathlib import Path
C=ct.CDLL(str(Path('bv_dyn.dll').resolve())).events
C.argtypes=[np.ctypeslib.ndpointer(np.float64),ct.c_int,ct.c_int,np.ctypeslib.ndpointer(np.float64)]
C.restype=ct.c_int
obs=np.genfromtxt('bv_raw.csv',names=True,delimiter=',')
k=obs['halfcycle'].astype(int)+6; sec=obs['sector']
epoch=T-3*P
q0=np.loadtxt('bv_orbit.txt')
def model(b,mass=6,sg=1,n=36,all=False,inc=75):
    # offsets in seconds. apsidal advance per sidereal year (degrees)
    t0,dp,h,j,aps,frac,di,node,p,e,m,w=b
    rate=np.deg2rad(aps)/365.25
    period=P+dp/D
    period/=1-rate*period/tau
    par=np.array([epoch+t0/D,period,np.hypot(h,j),np.arctan2(j,h),np.deg2rad(inc),np.deg2rad(node),p,e,1000-m*p/tau,w+(sg<0)*np.pi,np.deg2rad(di),mass/(1-frac),frac,rate])
    z=np.zeros((k.max()+1,4))
    if C(par,len(z),n,z)!=len(z):return np.ones(len(k))*1e6
    if all:return z
    return (z[k,0]-(epoch+P*k/2))*D+z[k,1]
def flat():
    t=obs['btjd'];dt=(t-2400)/1000;s2=k%2-.5
    for A in [np.c_[dt*0+1,dt,s2,s2*dt],np.c_[dt*0+1,dt,dt**2,s2,s2*dt,s2*dt**2]]:
        y=obs['late'];c=np.linalg.lstsq(A,y,rcond=None)[0];r=y-A@c
        print('apsidal trends',np.std(r),c.round(2))
    def fun(z):
        a,b,h,j,aps=z
        w=dt*np.radians(aps)*1000/365.25
        return y-(a+b*dt+s2*2/np.pi*P*D*(h*np.cos(w)+j*np.sin(w)))
    h=least_squares(fun,[700,-100,.003,.01,2],bounds=([-5000,-3000,-.08,-.08,0],[5000,3000,.08,.08,25]))
    print('precession',h.x,'rms',np.std(h.fun))
bounds=([-1e4,-1500,-.04,-.04,.03,.06,58,-210,198,.31,3.2,.1],[1e4,1500,.04,.04,20,.73,122,210,209,.68,4.2,1.1])
scale=np.array([300,1,.005,.01,3,.1,10,20,.55,.035,.08,.08])
def solve(mass=6,sg=1,node=0,n=36,seed=None,fix=None,inc=75,obs=obs,steps=30):
    b=np.array([600.,0,.006,.012,2.,.42,88,node,*q0]) if seed is None else seed.copy()
    if fix is None:fix={}
    free=[j for j in range(len(b)) if j not in fix]
    for j,c in fix.items():b[j]=c
    def run():return model(b,mass,sg,n,inc=inc)
    sig=np.hypot(obs['err'],np.where(sec==7,40,18))
    y=obs['late']
    for _ in range(3):
        adj=np.polyfit(k/2,y-run(),1)
        b[0]+=adj[1];b[1]+=adj[0]
    def residual(v):
        b[free]=v
        return np.r_[(y-run())/sig,(b[8:]-q0)/scale[8:],(b[6]-90)/10]
    def jac(v):
        y=residual(v)
        return np.array([(residual(v+dv)-y)/h for dv,h in zip(np.diag(scale[free]*1e-4),scale[free]*1e-4)]).T
    fit=least_squares(residual,b[free],bounds=np.array(bounds)[:,free],jac=jac,x_scale=scale[free],max_nfev=steps,ftol=1e-5)
    vals=residual(fit.x)
    return np.r_[mass,sg,n,vals@vals,np.std(y-run()),b]
if __name__=='__main__':
    flat()
    for sg in [1,-1]:
        for node in [0,30,155,90]:
            a=solve(6,sg,node,n=28,steps=18)
            print(a.round(5),flush=True)
            with open('bv_fits.txt','ab') as f:np.savetxt(f,[a])
