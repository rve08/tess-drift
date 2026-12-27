# claude4: posterior sampling with the extra scatter free. Flat priors on P, e (0 to emax), w, Tp, and the linear parameters; flat in log(scatter).
import numpy as np, emcee, sys, time
from check_model import *
EMAX=.95
def logp(q,mode,mt,mv,need=False,extra=None):
    P,h,k,ph=q[:,0],q[:,1],q[:,2],q[:,3]; e=h*h+k*k; w=np.arctan2(k,h); Tp=1950+ph*P
    lj=q[:,4:]; bad=(e>=EMAX)|(P<600)|(P>940)|(np.abs(ph)>.5)|(lj<np.log(.05)).any(1)|(lj>np.log(200)).any(1)
    e=np.where(bad,.5,e); P=np.where(bad,750,P); w=np.where(bad,.1,w); Tp=np.where(bad,1950.,Tp); lj=np.where(bad[:,None],1.,lj); o=np.zeros(len(q)); res={}
    if mode!='rv':
        var=e_t[mt]**2+np.where(s[mt],np.exp(lj[:,1:2]),np.exp(lj[:,0:1]))**2
        D=design_t(P,e,Tp,w,mt,extra); c,x2,ld,N,_=lin(D,y[mt],1/var); o+=-.5*(x2+np.log(var).sum(1)+ld); res['t']=(c,N)
    if mode!='time':
        var=e_v[mv]**2+np.exp(lj[:,-1:])**2
        D=design_v(P,e,Tp,w,mv); c,x2,ld,N,_=lin(D,v[mv],1/var); o+=-.5*(x2+np.log(var).sum(1)+ld); res['v']=(c,N)
        o=np.where(c[:,1]<=0,-np.inf,o)
    o=np.where(bad|~np.isfinite(o),-np.inf,o)
    return (o,e,w,Tp,res) if need else o
def run(mode,q0,nstep=12000,burn=4000,nw=64,seed=0,mt=None,mv=None,thin=20,extra=None):
    mt=np.ones(len(t),bool) if mt is None else mt; mv=np.ones(len(tv),bool) if mv is None else mv
    rng=np.random.default_rng(seed); nd=len(q0); p0=q0+rng.normal(size=(nw,nd))*np.r_[2,.02,.02,.005,[.1]*(nd-4)]
    np.random.seed(seed)
    S=emcee.EnsembleSampler(nw,nd,logp,args=(mode,mt,mv,False,extra),vectorize=True,moves=[(emcee.moves.DEMove(),.7),(emcee.moves.DESnookerMove(),.1),(emcee.moves.StretchMove(),.2)])
    S.run_mcmc(p0,nstep); tau=S.get_autocorr_time(tol=0); X=S.get_chain(discard=burn,thin=thin,flat=True)
    _,e,w,Tp,res=logp(X,mode,mt,mv,True,extra); out=dict(P=X[:,0],e=e,w=np.degrees(w),Tp=Tp)
    for k,(c,N) in res.items():                          # draw the linear parameters given the rest
        L=np.linalg.cholesky(np.linalg.inv(N)); z=c+np.einsum('nij,nj->ni',L,rng.normal(size=c.shape))
        if k=='t': out.update(A=z[:,3],semi=z[:,3]*np.sqrt(1-(e*np.cos(w))**2)); 
        else: out.update(gam=z[:,0],K=z[:,1])
    if 'A' in out and 'K' in out: out.update(zip(('Kab','semi','f','Mc','Mab'),derived(X[:,0],e,w,out['A'],out['K'])))
    J={'time':('jp','js'),'rv':('jv',),'joint':('jp','js','jv')}[mode]
    for i,n in enumerate(J): out[n]=np.exp(X[:,4+i])
    return out,tau,len(X)
def table(n,o,tau,N):
    print(f'== {n}: draws {N}, autocorr time {tau.max():.0f}')
    for k in ('P','e','w','Tp','A','semi','K','Kab','f','Mc','Mab','jp','js','jv'):
        if k in o: q=np.percentile(o[k],[2.5,16,50,84,97.5]); print('  %-5s %9.3f   68%% %9.3f to %9.3f   95%% %9.3f to %9.3f'%(k,q[2],q[1],q[3],q[0],q[4]),flush=True)
if __name__=='__main__':
    Q={'joint':[750.4,np.sqrt(.5)*np.cos(.127),np.sqrt(.5)*np.sin(.127),.007,np.log(15),np.log(12),np.log(1.)],'time':[753.8,.607,.084,-.008,np.log(14),np.log(13)],'rv':[752,np.sqrt(.58),.03,-.005,np.log(1.)]}
    for m in (sys.argv[1:] or ['joint','time','rv']):
        t0=time.time(); o,tau,N=run(m,np.array(Q[m])); table(m,o,tau,N); np.savez(f'mc_{m}.npz',**o); print('  %.0f s'%(time.time()-t0),flush=True)
