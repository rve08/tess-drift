from laps_fit import *
from pathlib import Path
import ctypes as ct
from scipy.optimize import least_squares
lib=ct.CDLL(str(Path('laps_dyn.dll').resolve()))
ptr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
lib.events.argtypes=[ptr,ct.c_int,ct.c_int,ptr]
def integrate(q,N,steps=96):
    out=np.empty((N,4))
    if lib.events(np.array(q,dtype=float),N,steps,out)!=N:return np.full_like(out,np.nan)
    return out
class Triple:
    def __init__(self,a):
        self.a=a
        self.tic=a.tic
        self.P=a.period+a.coef[-1]/D
        self.start=int(a.n.min())
        self.T=a.t.mean()+a.coef[0]/D+self.start*self.P
        self.index=(2*(a.n-self.start)+a.s).astype(int)
        self.N=self.index.max()+1
        self.pi=orbit(a.tic)
        self.inc=np.radians(float(stars[a.tic]['incl_deg']))
        self.ex=((a.coef[1]-a.coef[0])/D/self.P-.5)*np.pi/2
        self.own=np.c_[np.ones(len(a.t)),a.n-self.start]
        self.inv=np.linalg.pinv(self.own/a.e[:,None])/a.e[None,:]
    def config(self,x,flip=0):
        # t0 correction in days, P correction in days, e cos w, e sin w, i, node, mass fraction, outer P and Tp in sigma, total mass
        t,p,k,h,i,node,f,dp,dt,mass=x[:10]
        P,e,tp,w,dP,dT=self.pi
        if len(x)>10:e,w=x[10:]
        return np.array([self.T+t,self.P+p,np.hypot(k,h),np.arctan2(h,k),i,node,P+dp*dP,e,tp+dt*dT,w+flip*np.pi,self.inc,mass,f])
    def pred(self,x,flip=0,steps=96,allout=False):
        q=self.config(x,flip)
        arr=integrate(q,self.N,steps)
        if allout:return arr
        t,l,b,v=arr[self.index].T
        return (t-self.a.t)*D+l
    def guess(self,f=.5,node=0,flip=0,k=None,h=.02,mass=4,i=90,steps=96):
        x=np.array([0,0,self.ex if k is None else k,h,np.radians(i),node,f,0.,0.,mass])
        for _ in range(3):x[:2]-=self.inv@self.pred(x,flip,steps)/D
        return x
    def fit(self,x,flip=0,free=(0,1,2,3,6,7,8),steps=96,maxeval=60,extra=0,penalty=False):
        x=x.copy()
        idx=list(free)
        lo=np.array([-2,-.25,-.3,-.3,1.3,-7,.05,-2.,-2.,1.,.05,-6])
        hi=np.array([2,.25,.3,.3,1.85,7,.95,2.,2.,12.,.81,7])
        def fun(z):
            x[idx]=z
            res=self.pred(x,flip,steps)/np.hypot(self.a.e,extra)
            if penalty:res=np.r_[res,x[7:9],(x[9]-4)/2]
            return np.nan_to_num(res,nan=1e6)
        b=least_squares(fun,x[idx],bounds=(lo[idx],hi[idx]),x_scale='jac',max_nfev=maxeval,ftol=1.e-7)
        fun(b.x)
        return b.cost*2,x
def trial():
    for tic in ids:
        for j in 'AB':
            a=get(tic,j)
            u=Triple(a)
            print(tic,j,'T P e cos w',u.T,u.P,u.ex)
            x=u.guess(h=.05 if tic==ids[0] and j=='B' else 0)
            print(x[:2],np.round(u.pred(x)[:16],1))
            for step in (96,192):
                dt=u.pred(x,steps=step)-u.pred(x,steps=step*2)
                print(step, max(abs(dt)),max(abs(dt-u.own@(u.inv@dt))))
if __name__=='__main__':trial()
