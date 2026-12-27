import sys;sys.path.insert(0,'code')
from s219n import *
def ref(a):
    b=a;l,h_=lo.copy(),hi.copy()
    for k in range(6):
        l[8],h_[8]=b[1][8]-.03,b[1][8]+.03
        try:r=least_squares(res,np.clip(b[1],l+1e-9,h_-1e-9),bounds=(l,h_),x_scale=xs if k%2==0 else 'jac',max_nfev=40,loss='linear' if k>=2 else 'soft_l1',f_scale=5.,diff_step=1e-6)
        except Exception:break
        n=(res(r.x)**2).sum()
        if n<b[0]-1e-3:
            d=b[0]-n;b=(n,r.x)
            if d<.5 and k>=3:break
        elif k>=3:break
    return b
def one(a):
    g,seed=a;rng=np.random.default_rng(seed)
    try:r=fit(start(rng,g),g,30);return g,float((res(r.x)**2).sum()),r.x
    except Exception:return None
