"""Velocity-only period search with the linear inner phase. No timing delay passed to this scan."""
from r5_external import *
from scipy.optimize import least_squares
def study(tic):
    t,y,err=rvdata(tic)
    phase=TAU*(t-float(diag[tic]['p']))/float(diag[tic]['period'])
    u=np.hypot(err,2 if tic==ids[0] else 5)
    X=np.column_stack([np.ones_like(t),np.sin(phase),np.cos(phase)])
    H=np.linalg.qr(X/u[:,None])[0]
    def proj(A):
        z=A/u
        return z-(z@H)@H.T
    z=proj(y)
    def score(V):
        b=proj(V)
        return (b@z)**2/(b*b).sum(-1)
    vel=orbit(tic)(t)[1]
    c,se,q,s=line(np.column_stack([X,vel]),y,u)
    print(tic,'linear inner phase only',z@z,q,c[-1],se[-1],flush=True)
    # permutation of whitened residuals conditional on inner clock, refit inner orbit
    rng=np.random.default_rng(116)
    controls=np.array([rng.permutation(z) for i in range(25000)])
    gain=(controls@proj(vel))**2/np.sum(proj(vel)**2)
    print('gain',score(vel),'permutations',sum(gain>=score(vel)),flush=True)
    def objective(q):
        f,e,mu=q
        E=kepler(TAU*((t-t.mean())*f/1000+mu),e)
        b=np.column_stack([proj(np.cos(E)/(1-e*np.cos(E))),proj(np.sin(E)/(1-e*np.cos(E)))])
        return z-b@np.linalg.lstsq(b,z,rcond=None)[0]
    seeds=[]
    for f in np.arange(1/3,10,.05):
        for e in [0,.38,.72]:
            for mu in (np.arange(12)/12 if e else [0]):
                v=objective((f,e,mu))
                seeds.append((v@v,f,e,mu))
    result=[];seen=set()
    for _,f,e,mu in sorted(seeds):
        tag=(round(f*7),int(e*3))
        if tag in seen:continue
        seen.add(tag)
        fit=least_squares(objective,[f,e,mu],bounds=([1/3,0,-10],[10,.85,10]),max_nfev=100)
        freq,ec,m=fit.x
        result.append(dict(tic=tic,P=1000/freq,e=ec,tp=t.mean()-m*1000/freq,chi2=2*fit.cost))
        if len(result)>=140:break
    unique=[]
    for r in sorted(result,key=lambda r:r['chi2']):
        if not any(abs(r['P']/q['P']-1)<.01 for q in unique):unique.append(r)
    print(tic,[(round(r['P'],2),round(r['e'],2),round(r['chi2'],2)) for r in unique[:7]])
    return unique
if __name__=='__main__':save('r5_rvscan.csv',[r for tic in ids for r in study(tic)])
