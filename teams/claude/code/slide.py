# Control for one star: the clock-only orbit predicts Gaia's speeds with nothing left to adjust but the average speed. How often would a wrong orbit do as well?
# (a) the same orbit started at another date; (b) the clock orbits of the other flagged stars, as they are; (c) those orbits at random dates.
import sys,json,csv,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import joint_all as ja,detail as d
from multiprocessing import Pool
def orbit(tic):
    try:
        s=ja.Star(tic)
        if s.nt<9:return tic,None
        jt=8.;best=None
        for it in range(2):
            best=None
            for g in ja.scan(s,'t',jt,1.,Pmin=60,Pmax=6000)[:4]:
                for e in(.15,.5):
                    try:x=d.fitq(s,'t',jt,1.,[g[1],e,g[3],1.])
                    except Exception:continue
                    if best is None or x[1]<best[1]:best=x
            q,c,A,res=best;jt=float(np.clip(ja.jitter(res*np.hypot(s.oe,jt),s.oe,hi=400),3,None))
        return tic,(*map(float,q),float(A))
    except Exception as x:return tic,None
def chi(s,P,e,Tp,w,A,jv=.2):
    B=ja.basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)])*2*np.pi*ja.C*A/(P*86400*np.sqrt(1-e*e));wv=1/np.hypot(s.ve,jv);r=ja.lsq(s.Dv,s.v-B,wv)[1];return float((r**2).sum())
if __name__=='__main__':
    F=[r['tic'] for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))]
    with Pool(2) as p:O=dict(p.map(orbit,F,chunksize=2))
    json.dump(O,open('data/clock_orbits.json','w'));rng=np.random.default_rng(0)
    for t in sys.argv[1:]:
        s=ja.Star(t);q=O[t];none=float((ja.lsq(s.Dv,s.v,1/np.hypot(s.ve,.2))[1]**2).sum());me=chi(s,*q);P,e,Tp,w,A=q;sl=np.array([chi(s,P,e,Tp+x*P,w,A) for x in np.arange(0,1,.01)]);oth=np.array([chi(s,*O[u]) for u in F if O[u] and u!=t]);rn=[]
        for u in F:
            if O[u] and u!=t:
                a=O[u]
                for _ in range(40):rn.append(chi(s,a[0],a[1],a[2]+rng.random()*a[0],a[3],a[4]))
        rn=np.array(rn);print(t,'P %.0f e %.2f | no orbit %.0f, predicted orbit %.0f | (a) other start dates as good: %.0f%% (within 3: %.0f%%) | (b) other stars orbits as good: %d of %d | (c) other orbits at random dates: %d of %d (%.2f%%)'%(P,e,none,me,100*(sl<=me).mean(),100*(sl<=me+3).mean(),(oth<=me).sum(),len(oth),(rn<=me).sum(),len(rn),100*(rn<=me).mean()))
