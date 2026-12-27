"""Audit LP period aliases and parametric errors using Claude data."""
from r3_check import *
from scipy.optimize import differential_evolution
r=[r for r in read('../claude/times.csv') if r['tic']==TICS[0]]
t,y,err=np.array([[float(d[k]) for d in r] for k in ('time_btjd','oc_seconds','err_seconds')])
w=1/np.hypot(err,5)
X=np.column_stack([np.ones(len(r)),(t-t.mean())/1000,[d['type']=='s' for d in r]])
def solve(q,data):
    p,e,phase=q
    E=kepler(TAU*((t-t.mean())/p+phase),e)
    A=np.column_stack([X,np.cos(E),np.sin(E)*np.sqrt(1-e*e)])
    c=np.linalg.lstsq(A*w[:,None],data*w,rcond=None)[0]
    return (data-A@c)*w,np.linalg.norm(c[-2:])
if __name__=='__main__':
    def obj(q):return np.sum(solve(q,y)[0]**2)
    for cap in [.85,.95]:
        out=differential_evolution(obj,[(222,238),(0,cap),(0,1)],seed=23,popsize=40,tol=1e-8)
        print(out.x,out.fun,flush=True)
    b=next(r for r in read('r3_checks.csv') if r['model']=='free')
    p=float(b['P']);q0=[p,float(b['e']),((t.mean()-float(b['tp']))/p)%1]
    model=y-solve(q0,y)[0]/w
    rng=np.random.default_rng(42);samples=[]
    for j in range(600):
        z=model+rng.normal(size=len(y))/w
        a=least_squares(lambda q:solve(q,z)[0],q0,bounds=([300,0,-1],[350,.85,2]),x_scale=[1,.1,.03])
        samples.append([*a.x,solve(a.x,z)[1]])
    print('std',np.std(samples,axis=0),'quantile',np.percentile(samples,[16,84],axis=0))
