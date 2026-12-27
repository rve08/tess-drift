"""Pre-registered 'step' and decision per telescope, plus claude1's own frozen prediction, plus per-visit delays for the figure."""
from neowise import *
import gaia as GA
out={}
def step_of(F,off,n=300,seed=2):
    """delay in outer phase .05..12 minus delay in -.24..-.13, each a free number; all other times follow the prediction"""
    a=(F.oph>-.24)&(F.oph<-.13);b=(F.oph>.05)&(F.oph<.12);rest=~(a|b)
    F.ph0=F.ph0-F.w*rest/86400/PIN;C=np.hstack([off,a[:,None]*1.,b[:,None]*1.]);x=F.solve(C,x0=[0]*off.shape[1]+[-390,300]);bo=F.boot(C,n,seed,x0=x)
    pa,pb=wave(F.T[a],J).mean(),wave(F.T[b],J).mean();sa,sb=wave(F.T[a],Mo['plain_sine']).mean(),wave(F.T[b],Mo['plain_sine']).mean()
    F.ph0=F.ph0+F.w*rest/86400/PIN
    return dict(early=x[-2],late=x[-1],step=x[-1]-x[-2],err=sd(bo[:,-1]-bo[:,-2]),n_early=int(a.sum()),n_late=int(b.sum()),orbit_at_these_dates=pb-pa,sine_at_these_dates=sb-sa)
F=N();F.setnoise(np.ones(len(F.T))[:,None]*F.w[:,None]);print('NEOWISE',{k:round(float(v),1) for k,v in step_of(F,np.ones(len(F.T))[:,None]).items()},flush=True)
A=Fit(load());A.setnoise(np.hstack([A.B,A.w[:,None]]));print('ASAS-SN',{k:round(float(v),1) for k,v in step_of(A,A.B,120).items()},flush=True)
# claude1's prediction, frozen separately
c1=list(csv.DictReader(open('../raw/prediction_c1.csv')));tt_=np.array([float(r['btjd_tdb']) for r in c1]);dd=np.array([float(r['delay_orbit_s']) for r in c1])
def c1late(T):    # convert to lateness against my clock
    n=np.round((T-3936.3741865)/.7017656994);Te=3936.3741865+n*.7017656994+np.interp(T,tt_,dd)/86400
    k=np.round((Te-p0)/PIN);return (Te-p0-k*PIN)*86400
g=np.arange(-800,4300,50.);print('claude1 minus my prediction, s: median %.1f, largest %.1f'%(np.median(c1late(g)-delay(g,J)),np.max(np.abs(c1late(g)-delay(g,J)))))
# free delay per NEOWISE visit
vis=sorted(set(F.bl));C=np.array([(F.bl==v)*1. for v in vis]).T;x=F.solve(C,x0=[F.w[F.bl==v].mean() for v in vis]);bo=F.boot(C,300,x0=x)
np.savez('neo_visits.npz',t=[F.T[F.bl==v].mean() for v in vis],x=x,e=sd(bo),p=[F.w[F.bl==v].mean() for v in vis]);print('visit chi2 vs orbit %.1f for %d'%(np.sum(((x-[F.w[F.bl==v].mean() for v in vis])/sd(bo))**2),len(vis)))
