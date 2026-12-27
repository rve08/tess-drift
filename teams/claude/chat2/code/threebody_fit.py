import sys;sys.path.insert(0,'/home/claude/rv/tri');import lc,time,numpy as np
from scipy.optimize import least_squares
seed=int(sys.argv[1]);TM=float(sys.argv[2]);rng=np.random.default_rng(seed);T0=time.time();S0=np.load('s1b_1.npy');best=[];it=seed
# outlier visits in positions: same 5-sigma cut as the free orbit fit
sys.argv=['x','2130107726449834496','100','3000']
while time.time()-T0<TM:
    s=S0[it%6];lc.MIR=1. if (it//6)%2==0 else -1.;it+=2
    p=np.r_[s[1:15],2.35,.74,.6,.036,.045,0,0,.3,s[17],0,.045];p[14]=s[15]/1.31
    # sky angle by grid
    th=np.arange(-np.pi,np.pi,.2);c=[]
    for a in th: p[23]=a;c.append((np.clip(lc.res(p,True)['pos'],-6,6)**2).sum())
    p[23]=th[int(np.argmin(c))]
    ph=[14,15,16,17,18,19,20,21,24]
    def f1(x):q=p.copy();q[ph]=x;return lc.res(q,S=3.)
    try:
        r=least_squares(f1,p[ph],x_scale=lc.sc[ph],bounds=(lc.lb[ph],lc.ub[ph]),loss='soft_l1',f_scale=3,max_nfev=25,diff_step=1e-5);p[ph]=r.x
        for S in(3.,1.):
            r=least_squares(lc.res,np.clip(p,lc.lb+1e-9,lc.ub-1e-9),kwargs=dict(S=S),x_scale=lc.sc,bounds=(lc.lb,lc.ub),loss='soft_l1',f_scale=3,max_nfev=40,diff_step=1e-7);p=r.x
    except Exception as x: print(repr(x)[:100]);continue
    o=lc.res(p,True);best.append((r.cost,lc.MIR,*p));best.sort(key=lambda b:b[0]);np.save(f'lc_{seed}.npy',np.array(best))
    print(round(time.time()-T0),'cost %.0f mir %d | light curve %.0f/%d rv %.1f/14 pos %.0f/%d kepler %.2f quiet %.2f plx %.2f'%(r.cost,lc.MIR,(o['lc']**2).sum(),len(o['lc']),(o['rv']**2).sum(),(np.clip(o['pos'],-5,5)**2).sum(),len(o['pos']),(o['kep']**2).sum(),(o['quiet']**2).sum(),o['plx']),dict(zip(lc.N,np.round(p,3))),flush=True)
