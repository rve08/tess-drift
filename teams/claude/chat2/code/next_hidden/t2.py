"""Test 2: does the light centre slide along the orbit when the pair is eclipsed. Run on a star once its brightness per visit is there."""
from t1 import *
import warnings;warnings.filterwarnings('ignore')
def ready(s,r,shuffle=None):
    a,b=extract(s);
    if a.size==0 or a.shape[1]<20: raise ValueError('too few matched visits')
    if shuffle is not None: a=a.copy();k=np.random.default_rng(shuffle).permutation(a.shape[1]);a[5]=a[5][k]
    sol=[dict(q=[LIB[i][0],LIB[i][1],LIB[i][2]%tau,0.]) for i in r['top']]
    n=f'nh{s}'+('' if shuffle is None else 'x%d'%shuffle);np.savez(sl.G+f'cache/slide/{n}.npz',a=a,b=b,sol=json.dumps(sol));sl.BY[n]=dict(gaia_dr4=n,P_in=M[s]['P_in'],ra=M[s]['ra'],dec=M[s]['dec']);return n
def second(a):
    s,r,sh=a
    try:
        n=ready(s,r,sh);S=Star(n,clk=False);st=[]
        # orbit library: (P,e,M0) with w 0 or a quarter lap
        for i in r['top']:
            P,e,m=LIB[i]
            for w in (0,1.57,3.14,4.71):
                for ci in(-.5,.5): st.append([P/1000,min(e,.85),w,m,0.,ci]);st.append([P/1000,min(e,.85),w,m,1.57,ci])
        f=[]
        for p in st:
            c=np.clip(p,[.013,0,-19,-19,-19,-.99],[19,.89,19,19,19,.99]);f.append(sum(np.sum(np.minimum(x**2,25)) for x in S.parts(c,'SP')[0]))
        st=[st[i] for i in np.argsort(f)[:8]];z=S.fit('SP',st);d=S.sizes(S.p,'SP');g,p,fx,_=S.shift_test();lo=S.p[0]*1000
        return dict(gaia_dr4=s,shift=float(g),shift_p=float(p),fixed=float(fx),n=len(S.t),nrv=len(S.rt),sa=S.sa,sr=S.sr,p=S.p.tolist(),dG=float(np.ptp(S.g)),slide_sign=float(d['slide']*d['ap_pos']),**{k:float(v) for k,v in d.items()})
    except Exception as x: return dict(gaia_dr4=s,fail=repr(x)[:200])
