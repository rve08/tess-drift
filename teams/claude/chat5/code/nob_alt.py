import sys;sys.path.insert(0,'code')
import nob_lf as lf,numpy as np,pickle,time
from multiprocessing import get_context
def one(a):
    t,v,sc=a
    global _S
    if '_S' not in globals():_S={}
    if t not in _S:_S[t]=lf.LF(t)
    s=_S[t];s.scale=list(sc)
    try:c,x,p,_=s.fit(s.begin(v) if len(v)==10 else np.array(v),14,False);return float(np.exp(x[6])),c,p,x
    except Exception as e:return float(np.exp(v[6])),1e9,repr(e)[:80],v
def many(t,V,sc,n=2):
    with get_context('fork').Pool(n) as p:return sorted(p.imap_unordered(one,[(t,v,sc) for v in V]),key=lambda a:a[1])
