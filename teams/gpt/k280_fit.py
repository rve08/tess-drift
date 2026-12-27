import numpy as np,csv,sys
from pathlib import Path
from scipy.optimize import least_squares
from astropy.time import Time
root=Path('cache/280321964')
D=86400.
yr=365.25
tau=2*np.pi
pin=2.1733723
def read(n):return list(csv.DictReader(open(root/(n+'.csv'))))
def vec(r,n):
    return np.array([float(x) if x.strip() not in ('','null') else np.nan for x in r[n].strip('()').split(',')])
def bt(t):return Time(t+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
def gaia():
    pos=[]
    for r in read('EPOCH_ASTROMETRY'):
        if not r['parallax_factor_al'] or not r['obs_time_bary_corr']:continue
        z=vec(r,'centroid_pos_al')
        sig=vec(r,'centroid_pos_error_al')
        ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(z+sig)
        if ok.sum()<4:continue
        t=(np.mean(vec(r,'obs_time_tcb')[ok])+float(r['obs_time_bary_corr']))/D/1e9
        th=np.radians(np.mean(vec(r,'scan_pos_angle')[ok]))
        val=np.median(z[ok])
        err=max(1.48*np.median(abs(z[ok]-val)),np.median(sig[ok]))*1.253/np.sqrt(ok.sum())
        pos.append([t,val,err,th,float(r['parallax_factor_al']),float(r['g_mag'] or np.nan)])
    rv=[[float(r[k]) for k in ('obs_time_rv','radial_velocity','radial_velocity_error')] for r in read('EPOCH_PARAMETERS_RVS_SINGLE') if r['rv_validity_flag']=='true']
    for n,v in [('rv',rv),('pos',pos)]:
        a=np.array(sorted(v))
        a[:,0]=bt(a[:,0])
        np.savetxt('k280_'+n+'.txt',a)
def geo(t,q):
    per,e,m,w,ci,node=q
    M=(t-1000)*tau/(yr*per)+m
    E=M+.85*e*np.sign(np.sin(M))
    for _ in range(6):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=np.cos(E)-e
    y=np.sqrt(1-e*e)*np.sin(E)
    u=x*np.cos(w)-y*np.sin(w)
    z=x*np.sin(w)+y*np.cos(w)
    v=(np.sqrt(1-e*e)*np.cos(E)*np.cos(w)-np.sin(E)*np.sin(w))/(1-e*np.cos(E))
    return z,v,u*np.sin(node)+ci*z*np.cos(node),u*np.cos(node)-ci*z*np.sin(node)
class Series:
    def __init__(self,t,y,s,X):
        self.t,self.y,self.s,self.X=t,y,s,X
        self.b=np.linalg.pinv(X/s[:,None])
        self.r=self.proj(y)
    def proj(self,y):
        v=y/self.s
        return v-(self.X@(self.b@v))/self.s
    def solve(self,f):
        g=self.proj(f)
        a=g@self.r/(g@g)
        return a,self.r-a*g
    def trend(self,F):
        x=np.column_stack([self.X,F])/self.s[:,None]
        y=self.y/self.s
        b=np.linalg.lstsq(x,y,rcond=None)[0]
        return np.sum((y-x@b)**2),b,np.sqrt(np.diag(np.linalg.pinv(x.T@x)))
class Model:
    def __init__(self,skip=(),sap=False,inner=False,floors=(18,.45,.085),ffi=False,cut=False):
        data=list(csv.DictReader(open('k280_ffi.csv' if ffi else 'k280_times.csv')))
        t,y,err,s=np.array([[float(r[k]) for k in ['t','oc','err']]+[r['type']=='s'] for r in data if (r['flux']==('SAP_FLUX' if sap else 'PDCSAP_FLUX') or (ffi and r['sector']=='86' and r['product']=='qlp')) and int(r['sector']) not in skip]).T
        self.T=Series(t,y,np.hypot(err,floors[0]),np.c_[1-s,s,(t-2700)/1000])
        t,y,err=np.loadtxt('k280_rv.txt').T
        X=np.ones((len(t),1))
        if inner:X=np.c_[X,np.sin(t*tau/pin),np.cos(t*tau/pin)]
        self.V=Series(t,y,np.hypot(err,floors[1]),X)
        a=np.loadtxt('k280_pos.txt')
        if cut:a=a[abs(a[:,5]-11.23)<.025]
        t,y,err,theta,pf,self.mag=a.T
        self.sn,self.cs=np.sin(theta),np.cos(theta)
        x=(t-1000)/yr
        X=np.c_[self.sn,self.cs,pf,x*self.sn,x*self.cs]
        if inner:
            u=t*tau/pin
            X=np.c_[X,self.sn*np.sin(u),self.sn*np.cos(u),self.cs*np.sin(u),self.cs*np.cos(u)]
        self.A=Series(t,y,np.hypot(err,floors[2]),X)
        self.all=[self.T,self.V,self.A]
        self.time=np.concatenate([s.t for s in self.all])
        self.n=len(self.T.t)
        self.j=self.n+len(self.V.t)
    def compute(self,q):
        z,v,a,b=geo(self.time,q)
        shapes=[z[:self.n],v[self.n:self.j],a[self.j:]*self.sn+b[self.j:]*self.cs]
        return shapes,[s.solve(f) for s,f in zip(self.all,shapes)]
    def resid(self,q,mode='tva'):
        _,fits=self.compute(q)
        return np.concatenate([r for k,(a,r) in zip('tva',fits) if k in mode])
    def fit(self,start,lock=False,mode='tva',n=150):
        dx=int(lock)
        fun=lambda x:self.resid(np.r_[start[0],x] if lock else x,mode)
        b=least_squares(fun,start[dx:],bounds=([2,.00001,-100,-100,-.99999,-100][dx:],[150,.95,100,100,.99999,100][dx:]),max_nfev=n,ftol=1e-9,x_scale='jac')
        return 2*b.cost,np.r_[start[0],b.x] if lock else b.x
    def detail(self,q):
        shapes,sol=self.compute(q)
        (a,rt),(v,rv),(h,ra)=sol
        c,g,b=[s.b@((s.y-amp*f)/s.s) for s,f,(amp,r) in zip(self.all,shapes,sol)]
        p,e,m,w,ci,node=q
        si=np.sqrt(1-ci**2)
        ab=abs(a)/499.00478/si
        star=abs(v)*p/(tau*4.74047*si)
        mass=(ab+star)**3/p**2
        f=(star-abs(h)/b[2])/(ab+star)
        z=geo(np.array([3675.,4407.]),q)
        return dict(year=p,e=e,inc=np.degrees(np.arccos(ci)),M=m,w=w,node=node,chiT=rt@rt,chiV=rv@rv,chiA=ra@ra,chi=rt@rt+rv@rv+ra@ra,delay=a,K=v/np.sqrt(1-e*e),gamma=g[0],sky=h,plx=b[2],muE=b[3],muN=b[4],aEB=ab,a3=star,m3=mass*ab/(ab+star),mEB=mass*star/(ab+star),pairLight=f,t86=c[0]+c[2]*.975+a*z[0][0],v27=g[0]+v*z[1][1])
def show(m,q):
    print(' '.join('%s=%.4f'%(k,v) for k,v in m.detail(q).items()),flush=True)
def write(name,rows):
    with open('k280_'+name+'.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    gaia()
    m=Model()
    for s in m.all:print(len(s.t),s.t.min(),s.t.max(),s.r@s.r,s.b@(s.y/s.s))
    rng=np.random.default_rng(280)
    results=[]
    for i in range(64):
        q=[rng.uniform(6,23),rng.uniform(.05,.6),*rng.uniform(-3,3,2),rng.uniform(-.97,.2),rng.uniform(-3,3)]
        chi,x=m.fit(q,n=90)
        if not results or chi<min(y[0] for y in results):show(m,x)
        results.append((chi,x))
    results.sort(key=lambda y:y[0])
    write('seeds',[m.detail(q) for _,q in results])
    np.savetxt('k280_seed.txt',results[0][1])
