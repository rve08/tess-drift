from neowise import *
F=N();one=np.ones(len(F.T))[:,None];C=np.hstack([one,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]]);F.setnoise(C);x=F.solve(C)
res=F.res.copy();dep=F.depth.copy();m0=F.m.copy();g1,_,g2,_=ecl(F.ph0-(C@x)/86400/PIN);base=m0-res-(F.B@dep[:,0])*g1-(F.B@dep[:,1])*g2
rng=np.random.default_rng(3)
for truth in[(1,1),(0,0),(1.47,1.47)]:
    f1,_,f2,_=ecl(F.ph0-(C@np.array([0,*truth]))/86400/PIN);o=[]
    for _ in range(150):
        r=np.empty(len(res))
        for g in set(F.bl):
            for B in set(F.cam):
                i=np.where((F.bl==g)&(F.cam==B))[0]
                if len(i):r[i]=np.roll(res[i],rng.integers(len(i)))
        F.m=base+(F.B@dep[:,0])*f1+(F.B@dep[:,1])*f2+r;o.append(F.solve(C))
    o=np.array(o);print('planted',truth,'recovered',np.round(o.mean(0)[1:],3),'spread',np.round(o.std(0)[1:],3),'offset %.0f+-%.0f'%(o[:,0].mean(),o[:,0].std()),flush=True)
F.m=m0
print('--- which orbit does NEOWISE prefer? free offset, amplitude fixed at the prediction')
for sel,l in((None,'all visits'),('gap','gap only')):
    for n,mod in[*Mo.items(),('no wave',None)]:
        H=N(model=J if mod is None else mod);H.sig=F.sig.copy()
        T=H.T;wv=np.zeros(len(T)) if mod is None else H.w
        c=J['C'][0] if mod is None else mod['C'][0]
        H.ph0=(T-p0-(c[0]+c[1]*(T-tm)/TS+wv)/86400)/PIN
        k=np.ones(len(T)) if sel is None else H.gap*1.
        H.solve(np.ones(len(T))[:,None],wt=np.maximum(k,1e-9));u_=np.abs(H.res)/H.sig;L_=np.sum(k*np.where(u_<2.5,u_*u_,5*u_-6.25));print('%-11s %-18s loss %.1f'%(l,n,L_))
