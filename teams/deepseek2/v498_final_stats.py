import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_analysis as va
D=pd.read_csv('teams/deepseek2/v498_oc_eclmean.csv')
rng=np.random.default_rng(20261225)
for pn in ['A','B']:
    q=D[D.pair==pn]; t=q.time_btjd.to_numpy(); y=q.oc_seconds.to_numpy(); sig=q.err_seconds.to_numpy(); tm=t.mean()
    G,M=va.shapes(t); X0=np.c_[np.ones_like(t),t-tm]; X=np.c_[X0,G,M]
    def lsq(X):
        w=1/sig; qc,*_=np.linalg.lstsq(X*w[:,None],y*w,rcond=None); r=y-X@qc; return qc,np.sum((r/sig)**2)
    q0,chi0=lsq(X0); qf,chi1=lsq(X); cov=np.linalg.inv((X/sig[:,None]).T@(X/sig[:,None])); scale=chi1/(len(t)-4); cov*=scale
    print('\n',pn,'chi0 %.1f chi1 %.1f dof %d'%(chi0,chi1,len(t)-4),'q',np.round(qf,1),'se',np.round(np.sqrt(np.diag(cov)),1))
    # full-cycle ranges of model delay
    tg=np.linspace(t.min(),t.max(),5000); Gg,Mg=va.shapes(tg); pred=qf[2]*Gg+qf[3]*Mg; print('model range over data %.0f s ptp'%np.ptp(pred))
    # random orbits
    vals=[]
    for _ in range(300):
        P=rng.uniform(100,1500); tp=rng.uniform(0,P); Gg,Mg=va.shapes(t,P,va.EOUT,va.OMEGA,tp); Xr=np.c_[X0,Gg,Mg]
        _,ch=lsq(Xr); vals.append(chi0-ch)
    vals=np.array(vals); print('Gaia delta chi2 %.1f; frac random >= %.3f rank %d'%(chi0-chi1,np.mean(vals>=chi0-chi1),1+np.sum(vals>=chi0-chi1)))
    # ratio and its error roughly
    s1,s2=qf[2],qf[3]; se1,se2=np.sqrt(cov[2,2]),np.sqrt(cov[3,3]); print('s %.1f+-%.1f d %.1f+-%.1f'%(s1,se1,s2,se2))
# ratio B/A
print('\nMass estimate from amplitudes and light ratio .12')
for sA,dA,sB,dB in [(-761,343,1188,271)]:
    r=abs(sB/sA)
    a_phot=0.3784049364/0.5179327018; P=291.2610943/365.25; f=.12
    a_rel=a_phot*(1+f)/((1-f*r)/(1+r))
    M=a_rel**3/P**2
    print('r=%.2f a_phot=%.3f AU a_rel=%.2f AU Mtotal=%.1f Msun M_A=%.1f M_B=%.1f'%(r,a_phot,a_rel,M,M*r/(1+r),M/(1+r)))
