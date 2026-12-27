"""Blind Keplerian light-time fits. Only GPT measurements enter here."""
from pathlib import Path
import numpy as np, csv, time, sys
from scipy.optimize import minimize, brentq
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
base=Path(__file__).resolve().parent
TICS='427240420 256368884 159298033 30313682 141622065 278296621 261746657 220397947'.split()
TAU=2*np.pi
LO,HI=40.,30000.
def read(file):
    with (base/file).open(newline='') as f:return list(csv.DictReader(f))
def save(file,rows):
    with (base/file).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0])); wr.writeheader();wr.writerows(rows)
timings=read('times.csv')
events=defaultdict(list)
for r in read('events.csv'):
    if r['tic'] in TICS:events[r['tic'],r['type'],int(r['sector'])].append([float(r[k]) for k in ('cycle','time_btjd','err_seconds')])
inner={r['tic']:r for r in read('diagnostics.csv')}
def kepler(m,e):
    m=(m+np.pi)%TAU-np.pi
    x=m+.85*e*np.sign(m)
    for _ in range(5):
        s=np.sin(x)*e;f=x-s-m;g=1-e*np.cos(x)
        x-=f/(g-.5*f*s/g)
    return x
class Model:
    def __init__(self,tic,primary=False,exclude=True):
        self.tic=tic
        a=[r for r in timings if r['tic']==tic and (r['type']=='p' or not primary)
           and not (exclude and tic=='256368884' and int(r['sector'])==82)]
        self.t,self.y,self.err,self.c,self.sector=np.array([[float(r[k]) for r in a]
            for k in ('time_btjd','oc_seconds','err_seconds','cycle','sector')])
        self.err=np.hypot(self.err,5)
        self.s=np.array([r['type']=='s' for r in a])
        self.epoch=(min(self.t)+max(self.t))/2
        self.span=np.ptp(self.t)
        self.tn=(self.t-self.epoch)/self.span
        self.X=np.column_stack([np.ones(len(a)),(self.c-self.c.mean())/np.ptp(self.c)])
        if not primary:self.X=np.column_stack([self.X,self.s])
        tv=[];weights=[];idx=[]
        for i,r in enumerate(a):
            k=r['type'];cy,t,err=np.array(events[tic,k,int(r['sector'])]).T
            if len(t)!=int(r['n_eclipses']):
                # All rejected groups lost exactly one event. Require the unique
                # subset reproducing the stored weighted time, without re-clipping.
                assert len(t)==int(r['n_eclipses'])+1
                w=err**-2
                omit,=np.flatnonzero(abs((w@t-w*t)/(w.sum()-w)-self.t[i])<1e-8)
                ok=np.arange(len(t))!=omit
                t=t[ok];err=err[ok]
            assert len(t)==int(r['n_eclipses'])
            w=err**-2;w/=w.sum()
            assert abs(t@w-self.t[i])<1e-8
            tv.extend(t);weights.extend(w);idx.extend([i]*len(t))
        self.ts=(np.array(tv)-self.epoch)/self.span
        self.weights=np.array(weights)
        self.start=np.flatnonzero(np.diff(np.r_[-1,idx]))
        self.set_jitter(0.,0.)
    def set_jitter(self,jp,js):
        self.jp,self.js=jp,js
        self.w=1/np.hypot(self.err,np.where(self.s,js,jp))
        self.Q=np.linalg.qr(self.X*self.w[:,None])[0]
        self.z=self.project(self.y)
    def project(self,v):
        b=v*self.w
        return b-(b@self.Q)@self.Q.T
    def grid(self,nfreq=32,nphase=32):
        # First-pass search at weighted mean times. Keep local phase/eccentricity minima too.
        f=np.unique(np.r_[np.geomspace(self.span/HI,1,80),np.arange(1,self.span/LO,1/nfreq),self.span/LO])
        es=np.array([0,.22,.46,.66,.80,.90])
        ms=np.arange(nphase)/nphase
        errors=[]
        for i in range(0,len(f),36):
            m=TAU*(f[i:i+36,None,None,None]*self.tn+ms[None,None,:,None])
            E=kepler(m,es[None,:,None,None])
            u=self.project(np.cos(E));v=self.project(np.sin(E))
            uu=(u*u).sum(-1);vv=(v*v).sum(-1);uv=(u*v).sum(-1)
            uy=u@self.z;vy=v@self.z
            errors.append(self.z@self.z-(uy**2*vv+vy**2*uu-2*uv*uy*vy)/(uu*vv-uv**2))
        surf=np.concatenate(errors)
        from scipy.ndimage import minimum_filter
        minima=minimum_filter(surf,size=(3,3,3),mode=['nearest','nearest','wrap'])
        ii,jj,kk=np.where(surf==minima)
        seeds=[];seen=set()
        for ind in np.argsort(surf[ii,jj,kk]):
            i,j,k=ii[ind],jj[ind],kk[ind]
            if j==0 and i in seen:continue
            if j==0:seen.add(i)
            seeds.append([f[i],es[j],ms[k]])
        return np.array(seeds)
    def average(self,v):
        return np.add.reduceat(v*self.weights,self.start)
    def solve(self,args,full=False,smear=True):
        f,e,mu=args
        t=self.ts if smear else self.tn
        E=kepler(TAU*(f*t+mu),e)
        c=np.cos(E);s=np.sin(E)
        avg=self.average if smear else lambda x:x
        A=np.column_stack([self.X,avg(c),avg(s)])
        coef=np.linalg.lstsq(A*self.w[:,None],self.y*self.w,rcond=None)[0]
        a,b=coef[-2:]
        res=self.y-A@coef
        cost=(res*self.w)@(res*self.w)
        if full:
            K=np.hypot(a,b/np.sqrt(1-e*e))
            return cost,res,K,np.arctan2(a,b/np.sqrt(1-e*e)),coef
        der=(b*c-a*s)/(1-e*c)
        grad=-2*np.array([avg(der*TAU*t),avg(der*s),avg(der*TAU)])@(res*self.w**2)
        return cost,grad
    def optimize(self,seed,fix=None,smear=True):
        bounds=[(self.span/HI,self.span/LO) if fix is None else (fix,fix),(0,.9),(None,None)]
        z=minimize(lambda x:self.solve(x,smear=smear),seed,method='L-BFGS-B',jac=True,bounds=bounds,
                   options=dict(ftol=1e-12,gtol=1e-6,maxiter=180,maxls=40))
        z.x[2]%=1
        return np.r_[z.fun,z.x]
    def search(self,extra=(),n=180,dense=False):
        seeds=self.grid(56,48) if dense else self.grid()
        # Multiple shapes and phases at the same frequency are allowed.
        seeds=list(seeds[:n])+list(extra)
        rows=sorted((self.optimize(seed) for seed in seeds),key=lambda q:q[0])
        found=[]
        for r in rows:
            if all(abs(r[1]-v[1])>1.e-4 or abs(r[0]-v[0])>.01 for v in found):
                found.append(r)
        return np.array(found)
    def describe(self,r):
        score,f,e,mu=r
        val,res,k,om,coef=self.solve(r[1:],True)
        p=self.span/f
        return dict(tic=self.tic,P_d=p,e=e,K_s=k,omega_deg=np.rad2deg(om)%360,
            epoch_btjd=self.epoch,M_cycles=mu,Tperi_btjd=self.epoch-mu*p,
            mass_function_solar=(k/499.004784)**3/(p/365.25)**2,
            chi2=val,dof=len(self.y)-self.X.shape[1]-5,jitter_p=self.jp,jitter_s=self.js,
            rms_p=np.sqrt(np.mean(res[~self.s]**2)),rms_s=np.sqrt(np.mean(res[self.s]**2)) if self.s.any() else None,
            span_d=self.span,chi_linear=self.z@self.z)
def one(tic):
    start=time.time()
    m=Model(tic)
    raw=m.search(n=150)
    items=[dict(stage='formal',**m.describe(v)) for v in raw[:25]]
    # Estimate excess scatter separately, based on residuals about a primary-led fit.
    prim=Model(tic,True)
    psol=prim.search(n=100)
    items.extend(dict(stage='primary',**prim.describe(v)) for v in psol[:25])
    seeds=[v[1:] for v in raw[:30]]
    for v in psol[:25]:
        f,e,mu=v[1:];period=prim.span/f
        seeds.append([m.span/period,e,(mu+(m.epoch-prim.epoch)/period)%1])
    fit=psol[0]
    _,_,_,_,coef=prim.solve(fit[1:],True)
    f,e,mu=seeds[len(raw[:30])]
    E=kepler(TAU*(m.ts*f+mu),e)
    res=m.y-m.average(coef[-2]*np.cos(E)+coef[-1]*np.sin(E))-coef[1]*(m.c-m.c.mean())/np.ptp(prim.c)
    def jitter(err):
        out=[]
        for group in (~m.s,m.s):
            v=err[group];w=m.err[group]
            v=v-np.average(v,weights=1/w**2)
            fn=lambda j:np.sum(v*v/(w*w+j*j))-len(v)
            out.append(brentq(fn,0,1e5) if fn(0)>0 else 0.)
        return out
    for _ in range(4):
        m.set_jitter(*jitter(res))
        opt=min((m.optimize(seed) for seed in seeds[:12]+seeds[-min(len(psol),25):]),key=lambda v:v[0])
        res=m.solve(opt[1:],True)[1]
    result=m.search(seeds,n=220)
    items.extend(dict(stage='joint',**m.describe(v)) for v in result[:90])
    save('r3_'+tic+'.csv',items)
    print(tic,round(time.time()-start,1),[round(x,2) for x in [m.jp,m.js]],[(round(m.span/r[1],2),round(r[0]-result[0,0],2)) for r in result[:12]],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:list(pool.map(one,TICS))
