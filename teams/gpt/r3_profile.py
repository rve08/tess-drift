from r3_fit import *
from scipy.ndimage import minimum_filter

def setup(tic):
    m=Model(tic)
    orig=[r for r in read('r3_'+tic+'.csv') if r['stage']=='joint']
    m.set_jitter(float(orig[0]['jitter_p']),float(orig[0]['jitter_s']))
    return m,orig

def fine(tic):
    m,orig=setup(tic)
    # Independent second grid, alternate phase origin and approximate sector
    # averages for finding seeds. All optimized scores use exact event weighting.
    n=3 if tic in TICS[-2:] else 1
    ts=[]
    for i,lo in enumerate(m.start):
        hi=m.start[i+1] if i+1<len(m.start) else len(m.ts)
        v=m.ts[lo:hi];w=m.weights[lo:hi]
        if n>1:
            ts.append(np.interp((np.arange(n)+.5)/n,np.cumsum(w)-w/2,v))
        else:ts.append([v@w])
    t=np.array(ts)
    ef=np.array([.02,.18,.38,.55,.72,.82,.9])
    f=np.unique(np.r_[np.geomspace(m.span/HI,1,92),np.arange(1,m.span/LO,1/(55 if n==3 else 37)),m.span/LO])
    phase=(np.arange(42)+.45)/42
    surf=[]
    for i in range(0,len(f),15):
        E=kepler(TAU*(f[i:i+15,None,None,None,None]*t+phase[None,None,:,None,None]),ef[None,:,None,None,None])
        u=m.project(np.cos(E).mean(-1));v=m.project(np.sin(E).mean(-1))
        uu=(u*u).sum(-1);vv=(v*v).sum(-1);uv=(u*v).sum(-1)
        uy=u@m.z;vy=v@m.z
        surf.append(m.z@m.z-(uy**2*vv+vy**2*uu-2*uv*uy*vy)/(uu*vv-uv**2))
    surf=np.concatenate(surf)
    minima=minimum_filter(surf,size=(3,3,3),mode=['nearest','nearest','wrap'])
    ii,jj,kk=np.where(surf==minima)
    seeds=[]
    for ind in np.argsort(surf[ii,jj,kk])[:(240 if n==3 else 60)]:
        i,j,k=ii[ind],jj[ind],kk[ind]
        seeds.append([f[i],ef[j],phase[k]])
    sols=[m.optimize(row) for row in seeds]
    for r in orig:
        sols.append(np.array([float(r['chi2']),m.span/float(r['P_d']),float(r['e']),float(r['M_cycles'])]))
    # Explicit, multi-start slices through long-period valleys.
    if tic in ['30313682','141622065','278296621','159298033','261746657']:
        for p in np.geomspace(1050,HI,22):
            a=m.span/p
            seedidx=np.argsort(surf[abs(f-a).argmin()].ravel())[:4]
            for u in seedidx[::2]:
                j,k=divmod(u,len(phase))
                opt=m.optimize([a,ef[j],phase[k]],fix=a)
                sols.append(m.optimize(opt[1:]))
    sols.sort(key=lambda r:r[0])
    best=sols[0][0];keep=[]
    for r in sols:
        if r[0]>best+15:break
        if all(abs(r[1]-v[1])>.0003 or abs(r[0]-v[0])>.05 for v in keep):keep.append(r)
    save('modes_'+tic+'.csv',[dict(delta=v[0]-best,**m.describe(v)) for v in keep])
    print(tic,[(round(float(m.span/r[1]),2),round(float(r[0]-best),2)) for r in keep[:16]],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:list(pool.map(fine,TICS[::-1]))
