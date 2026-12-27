# Maximum-likelihood fits with free extra scatter, from many starts.
import numpy as np, sys, json
from scipy.optimize import minimize
from check_model import *
def nll(q,mode,mt,mv,extra=None,yy=None,vv=None,full=False,jfix=None):
    P,h,k,ph=q[:4]; e=h*h+k*k
    if e>=.95 or not 100<P<3000: return 1e10
    w=np.arctan2(k,h); Tp=1950+ph*P; o=0; out={}
    lj=list(q[4:]) if jfix is None else list(np.log(jfix))
    if mode!='rv':
        jp,js=np.exp(lj[0]),np.exp(lj[1]); var=(e_t**2+np.where(s,js,jp)**2)[mt][None]
        D=design_t(P,e,Tp,w,mt,extra); c,x2,ld,N,r=lin(D,(y if yy is None else yy)[mt],1/var); o+=x2[0]+np.log(var).sum(); out['t']=(c[0],x2[0],r[0])
    if mode!='time':
        jv=np.exp(lj[-1]); var=(e_v**2+jv**2)[mv][None]
        D=design_v(P,e,Tp,w,mv); c,x2,ld,N,r=lin(D,(v if vv is None else vv)[mv],1/var); o+=x2[0]+np.log(var).sum(); out['v']=(c[0],x2[0],r[0])
    return (o,e,w,Tp,out) if full else o
def fit(mode,mt=None,mv=None,extra=None,yy=None,vv=None,starts=None,jfix=None,seed=0,nst=24):
    mt=np.ones(len(t),bool) if mt is None else mt; mv=np.ones(len(tv),bool) if mv is None else mv
    rng=np.random.default_rng(seed); best=None
    if starts is None:
        starts=[]
        for _ in range(nst):
            e=rng.uniform(.05,.7);w=rng.uniform(-.6,.8);starts.append([rng.uniform(720,780),np.sqrt(e)*np.cos(w),np.sqrt(e)*np.sin(w),rng.uniform(-.08,.08)])
    nj={'time':[np.log(12),np.log(12)],'rv':[np.log(1.5)],'joint':[np.log(12),np.log(12),np.log(1.5)]}[mode] if jfix is None else []
    for q0 in starts:
        q=np.r_[q0,nj]; sc=np.r_[5,.08,.08,.02,[.3]*len(nj)]
        f=lambda z:nll(q+z*sc,mode,mt,mv,extra,yy,vv,False,jfix)
        z=np.zeros(len(q))
        for _ in range(4):
            r=minimize(f,z,method='Nelder-Mead',options=dict(maxiter=4000,maxfev=4000,xatol=1e-5,fatol=1e-7,adaptive=True)); 
            if np.abs(r.x-z).max()<1e-3: break
            z=r.x
        if best is None or r.fun<best[0]-1e-6: best=(r.fun,q+r.x*sc)
    o,e,w,Tp,out=nll(best[1],mode,mt,mv,extra,yy,vv,True,jfix)
    d=dict(P=best[1][0],e=e,w=np.degrees(w),Tp=Tp,nll=o,q=best[1],jit=np.exp(best[1][4:]) if jfix is None else jfix)
    if 't' in out: d.update(A=out['t'][0][3],chi2t=out['t'][1],ct=out['t'][0],rt=out['t'][2])
    if 'v' in out: d.update(gam=out['v'][0][0],K=out['v'][0][1],chi2v=out['v'][1],rv=out['v'][2])
    if 't' in out and 'v' in out: d.update(zip(('Kab','semi','f','Mc','Mab'),derived(d['P'],e,w,d['A'],d['K'])))
    elif 't' in out: d['semi']=d['A']*np.sqrt(1-(e*np.cos(w))**2)
    return d
def show(n,d):
    print('%-26s'%n,' '.join(f'{k}={float(d[k]):.4g}' if k not in('P','Tp') else f'{k}={float(d[k]):.2f}' for k in('P','e','w','Tp','A','semi','K','gam','Kab','f','Mc','Mab','chi2t','chi2v','nll') if k in d),'jit',np.round(d['jit'],2),flush=True)
if __name__=='__main__':
    for m in ('time','rv','joint'): show(m,fit(m))
