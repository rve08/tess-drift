from laps_trials import *
from concurrent.futures import ProcessPoolExecutor
def attempt(index):
    rng=np.random.default_rng(3200+index)
    u=Triple(get(ids[0],'B'))
    for _ in range(25):
        e=rng.uniform(.19,.53)
        w=u.pi[3]+rng.uniform(-.74,.74)
        node=rng.uniform(-.35,.35)+(np.pi if rng.uniform()<.25 else 0)
        x=np.r_[.011,0.,.025,rng.uniform(.02,.115),np.pi/2,node,rng.uniform(.23,.72),rng.uniform(-1.9,1.9),rng.uniform(-1.9,1.9),4.,e,w]
        flip=index%2
        for n in range(5):
            r=u.pred(x,flip,44)
            if not np.all(np.isfinite(r)) or max(abs(r))>1.8e6:break
            x[:2]-=(u.inv@r)/D
        if np.all(np.isfinite(r)) and abs(x[1])<.17 and abs(x[0])<.5 and max(abs(r))<9e4:break
    else:return None
    def objective(q):
        arr=u.pred(q,flip,44,True)[u.index]
        timing=((arr[:,0]-u.a.t)*D+arr[:,1])/np.hypot(u.a.e,70)
        priors=np.r_[q[7:9],(q[10]-u.pi[1])/.16715,(q[11]-u.pi[3])/.39,(q[6]-.5)/.18,(q[3]-.06)/.05]
        return np.nan_to_num(np.r_[timing,priors,np.maximum(0,arr[:,2]-.006)/.0006],nan=1.e6)
    idx=[0,1,2,3,5,6,7,8,10,11]
    def fun(z):
        x[idx]=z
        return objective(x)
    fit=least_squares(fun,x[idx],bounds=([-1,-.2,-.08,-.14,-.6,.12,-2,-2,.185,-.25],[1,.2,.1,.19,3.8,.85,2,2,.61,1.306]),x_scale='jac',max_nfev=90,ftol=1.e-6)
    fun(fit.x)
    z=describe(u,x,flip,44)
    return dict(trial=index,score=2*fit.cost,**z)
if __name__=='__main__':
    out=[]
    with ProcessPoolExecutor(5) as pool:
        for i,z in enumerate(pool.map(attempt,range(80))):
            if z:
                out.append(z)
                if z['score']==min(v['score'] for v in out):
                    print(i,z['score'],z['chi'],z['rms'],np.round(extract(z),4),flush=True)
                    save('laps_explore.csv',out)
    save('laps_explore.csv',out)
