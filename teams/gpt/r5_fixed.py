"""Cross-test periods preferred by spectroscopy, without transferring velocity phase."""
from r5_orbit import *
def check(tic):
    m=Fit(tic,combined(tic))
    rows=[]
    for p in ([752.43,385.,393.97,1477.64] if tic==ids[0] else [545.86,268.66,289.52,738,1388,581.9]):
        f=m.span/p
        seeds=np.array([[f,e,mu] for e in [0,.3,.5,.75,.9] for mu in np.arange(60)/60])
        cost=np.array([m.solve(q)[0] for q in seeds])
        best=min([m.optimize(seeds[i],fix=f) for i in np.argsort(cost)[:15]],key=lambda r:r[0])
        rows.append(dict(tic=tic,P=p,e=best[2],chi2=best[0]))
    return rows
if __name__=='__main__':save('r5_fixed.csv',[r for tic in ids for r in check(tic)])
