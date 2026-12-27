import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_analysis as va
d=va.DF
t=d.time_btjd.to_numpy(); y=d.oc_seconds.to_numpy(); sig=d.err_seconds.to_numpy()
sgn=np.where(d.pair.to_numpy()=='A',-1.0,1.0)
tm=2600.;
def design(P=va.POUT,e=va.EOUT,w=va.OMEGA,tp=va.TPERI,incM=True):
    G,M=va.shapes(t,P,e,w,tp)
    cols=[np.ones_like(t)]
    for pn in ['A','B']:
        m=(d.pair==pn).to_numpy(); cols.append((m*(t-tm)/365.25).astype(float))
    cols.append(sgn*G)
    if incM: cols.append(sgn*M)
    return np.array(cols).T
def rss(P=va.POUT,e=va.EOUT,w=va.OMEGA,tp=va.TPERI,incM=True):
    X=design(P,e,w,tp,incM);q,*_=np.linalg.lstsq(X,y,rcond=None);r=y-X@q;return np.sum(r*r),q,r
r0,q0,r_lin=rss(incM=False); r1,q1,r_full=rss(incM=True)
print('n',len(y),'linear rss',r0,'full rss',r1,'delta',r0-r1,'rms full',r_full.std())
F=((r0-r1)/2)/(r1/(len(y)-6)); print('F',F,'p (scipy)',__import__('scipy.stats',fromlist=['f']).f.sf(F,2,len(y)-6))
print('q',np.round(q1,1))
# random
rng=np.random.default_rng(100)
ds=[]
for _ in range(300):
    P=rng.uniform(100,1500);tp=rng.uniform(0,P)
    rr,_,_=rss(P,va.EOUT,va.OMEGA,tp,incM=True); ds.append(r0-rr)
ds=np.array(ds); print('random median delta',np.median(ds),'frac>=gaia',np.mean(ds>=r0-r1),'rank',1+np.sum(ds>=r0-r1))
