from e4_data import *
from scipy.optimize import minimize_scalar
events=[[3525.92],[2260.63,2303.48,2990.69,3033.72],[2372.425,3089.58,4093.46],[3692.00]]
tol=[1.,.55,1.8,.85]
def prepare(i):
 g=read(D/f'g{i}.csv')
 allg=sorted(g,key=lambda r:-float(r['y']))
 use=[r for r in allg if float(r['y'])>[.06,.065,.12,.1][i]]
 groups=[np.array([float(r['t']) for r in g if r['b']==u['b']]) for u in use]
 tt=np.array([float(r['t']) for r in use])
 ts=np.concatenate([np.load(f)[0] for f in D.glob(f'lc{i}_*.npy') if f.stem!='lc1_89'])
 return tt,groups,ts
def find(i,ground,tess):
 # independent phase anchors for opposite conjunctions
 x=ground-ground[0] if i in (0,2) else ground-tess[1 if i==1 else 0]
 y=tess-tess[1 if i==1 else 0]
 delta=np.abs(np.r_[x,y]);width=np.r_[np.full(len(x),tol[i]),np.full(len(y),[.5,.32,.55,.5][i])]
 good=delta>10;d=delta[good];w=width[good]
 n=np.arange(1,260);q=d[:,None]/n;q=q[(q>=20)&(q<=1600)]
 phase=d[:,None]/q
 a=np.abs(phase-np.rint(phase))*q/w[:,None]
 score=(np.maximum(0,1-a**2)).sum(axis=0)
 j=np.argmax(score+q*1.e-10)
 return score[j],q[j]
def run(i):
 g,pools,ts=prepare(i);t=np.array(events[i]);s,p=find(i,g,t)
 print(i,'free',s,p,flush=True)
 rng=np.random.default_rng(71020+i)
 for mode in ['shuffle','uniform']:
    scores=[]
    for b in range(999):
        if mode=='shuffle':
            a=np.empty(len(g))
            for u in set(map(id,pools)):pass
            for k in set(map(len,pools)):
                j=np.array([len(v)==k for v in pools]);a[j]=rng.choice(pools[np.where(j)[0][0]],sum(j),replace=False)
            v=rng.choice(ts,len(t),replace=False)
        else:
            a=np.array([rng.uniform(u.min(),u.max()) for u in pools]);v=rng.uniform(ts.min(),ts.max(),len(t))
        scores.append(find(i,a,v)[0])
    print(i,mode,(1+sum(np.array(scores)>=s))/1000,np.percentile(scores,[95,99]),flush=True)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(4) as pool:list(pool.map(run,range(4)))
