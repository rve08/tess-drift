# Controls for the third star in TIC 396486931. (1) speeds of star C shuffled over the visits, 200 runs. (2) star C's orbit shifted in time. (3) halves of the visits.
from t3 import *
from t4 import model,st,x0
from multiprocessing import Pool
S=S396('396486931'); b1=np.load('best396.npy'); base=opt(S,lambda q:S.chi(model(q)),b1[:6],st); base=opt(S,lambda q:S.chi(model(q)),base[1],[a/2 for a in st])
def gain(ex):
    best=0;arg=None
    for KC in (20,36,55):
        g=opt(S,lambda q:S.chi(model(q,True,ex)),np.r_[base[1],.05,KC],st+[.03,8])
        if base[0]-g[0]>best: best=base[0]-g[0];arg=g[1]
    return best,arg
def shuf(i):
    rng=np.random.default_rng(i); return gain(-S.out[rng.permutation(len(S.out))])[0]
def shift(dt):
    c=S.c; o,_=outer(S.d.t-dt,c['P'],c['e'],c['Tp'],c['w']); g=gain(-o); return dt,g[0],(g[1][7] if g[1] is not None else 0),(g[1][6] if g[1] is not None else 0)
if __name__=='__main__':
    r=gain(-S.out); print('real: drop %.1f'%r[0],np.round(r[1],3),flush=True)
    with Pool(2) as p:
        z=np.array(p.map(shuf,range(200),chunksize=5)); np.save('ctl396.npy',z); print('shuffled 200: max %.1f, 95%% %.1f, median %.1f; at least the real one: %d'%(z.max(),np.quantile(z,.95),np.median(z),(z>=r[0]).sum()),flush=True)
        T=p.map(shift,np.arange(-280,281,40)); np.save('shift396.npy',np.array(T)); print('time shift of star C orbit (days): drop, K_C'); print(' '.join('%d:%.0f(%.0f)'%(a,b,c) for a,b,c,e in T))
