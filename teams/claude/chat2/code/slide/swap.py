
from go import *
D=json.load(open(W+'/all.json'));DON=[t for t,o in D.items() if 'SP' in o and 'p' in o]
def swap(t):
    """this star's clock against the S+P orbits of 20 other stars"""
    try:
        s=S(t);
        if s.c is None or len(s.c['t'])<8 or np.median(s.c['e'])>1500: return t,[]
        s.se=0.;rng=np.random.default_rng(int(t)%2**32);R=[]
        w=1/s.c['e'];_,r=s.lin(s.O,s.c['y'],w);s.se=np.sqrt(max(0,np.var(r/w)-np.median(s.c['e'])**2))
        for u in rng.permutation([x for x in DON if x!=t])[:20]:
            s.p=np.array(D[u]['p']);a=s.clock_test(400);R.append((a['sig'],a['better']))
        return t,R
    except Exception as x: return t,[]
