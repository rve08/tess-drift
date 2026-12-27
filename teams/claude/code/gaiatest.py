import sys,numpy as np;sys.path.insert(0,'claude');import ltte as L
from scipy.optimize import least_squares
from scipy.stats import chi2 as X2
F={'claude':'claude/times.csv','gpt':'/mnt/user-data/uploads/tess-drift/teams/gpt/times.csv','deepseek':'/mnt/user-data/uploads/tess-drift/teams/deepseek/times.csv'}
G={427240420:(322.7055,.31,.2795,-142.818+936.875,194.36,'ps'),256368884:(732.2547,1.55,.40465,157.42+936.875,340.89,'p')}
for tic,(P,dP,e0,tau,om,ty) in G.items():
    for nm,fn in F.items():
        t,y,e,s=L.load(tic,ty,fn);w=1/np.hypot(e,5);n=len(t)
        x=(t-t.mean())/1000;M=np.c_[tuple([(~s)*1.,x]+([s*1.] if s.any() else []))];b,*_=np.linalg.lstsq(M*w[:,None],y*w,rcond=None);c0=(((y-M@b)*w)**2).sum()
        def fixed(p,ec,ta,omg=None):
            r,K,b=L.sol(t,y,w,s,p,ec,ta);return (r**2).sum(),K,(np.degrees(np.arctan2(b[-1],b[-2]))%360)
        c,K,o=fixed(P,e0,tau)
        # same shape at wrong times: how special is Gaia's phase? and how special its period?
        per=np.array([fixed(q,e0,tau)[0] for q in np.linspace(P*.4,P*2.2,900)])
        best=min((least_squares(lambda p:L.sol(t,y,w,s,*p)[0],[P*f,e0,tau+P*k],bounds=([P*.5,0,-1e5],[P*1.8,.85,1e5]),x_scale=[P*.01,.05,P*.05],max_nfev=80) for f in(.85,.95,1.,1.05,1.2) for k in(0,.33,.66)),key=lambda r:r.cost)
        print(f"{tic} {nm:8s} n={n} line chi2={c0:.0f} -> Gaia's P,e,T0 fixed: {c:.1f} (dof {n-4-s.any()}), K={K:.0f} lt-s, omega={o:.0f} (Gaia {om:.0f} or {(om+180)%360:.0f}) | free fit P={best.x[0]:.1f} e={best.x[1]:.2f} chi2={2*best.cost:.1f} | wrong periods as good: {(per<=c).mean():.3f}")
