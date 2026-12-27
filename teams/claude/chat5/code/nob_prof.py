# other laps for the slow systems: all light, lap held fixed
import sys;sys.path.insert(0,'code')
import nob_lf as lf,nob_o as o,numpy as np,pickle,time
from multiprocessing import get_context
_S={}
def job(a):
    t,P=a;b=pickle.load(open(f'nob/fin_{t}_0.pkl','rb'))
    if t not in _S:_S[t]=lf.LF(t,gaia=True);_S[t].scale=list(b['scale'])
    s=_S[t];best=None;r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'));S=s.S
    f=s.__class__.parts;fixed=np.log(P)
    class W:pass
    def parts(v):v=np.array(v);v[6]=fixed;return f(s,v)
    s.parts=parts;st=[]
    # start 1: the best orbit with only the lap changed; start 2: the formula orbit refitted at this lap
    x=b['x'].copy();x[9]+=0;st.append(x)
    try:
        R=r['R'];N=o.nuis(R,r['Tm'],r['sl']);w=1/R[:,3];Q=np.linalg.qr(N*w[:,None])[0];c,p=min((o.polg((P,)+tuple(q[1:]),R,r['Tm'],Q,w,*S['P'],fix=True) for q in [r['best'],(P,.5,.3,1.,3000.,.5),(P,.5,.8,4.,3000.,.5)]),key=lambda a:a[0]);st.append(s.begin(s.start(p)))
    except Exception as e:print(e)
    for v in st:
        v[6]=fixed
        try:
            c,x,p,_=s.fit(v,10,False)
            if best is None or c<best[0]:best=(c,p,x)
        except Exception as e:pass
    print(t,'lap %.0f'%P,'misfit %.0f (best fit %.0f)'%(best[0],b['c']),best[1],flush=True);pickle.dump((t,P,best),open(f'nob/prof_{t}_{P:.0f}.pkl','wb'));return t,P,best[0]-b['c']
if __name__=='__main__':
    J=[(466187603,P) for P in(1250,2300,2400,2620,2750,3000,3500)]+[(29046597,P) for P in(1540,2700,2900,3300,3600,4200,5000)]
    with get_context('fork').Pool(2) as p:p.map(job,J,chunksize=1)
