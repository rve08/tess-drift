from k280_fit import *
q0=np.loadtxt('k280_seed.txt')
m=Model()
def short(label,m,q):
    d=m.detail(q)
    print(label,*[round(float(d[k]),3) for k in ('year','e','inc','chi','delay','K','sky','plx','muE','muN','m3','mEB','pairLight','v27')],flush=True)
def stress():
    short('base',m,q0)
    for skip in [(18,),(19,),(25,),(52,),(58,),(59,),(79,),(18,19,25),(52,58,59)]:
        a=Model(skip=skip)
        short(skip,a,a.fit(q0)[1])
    for args in [dict(sap=True),dict(inner=True),dict(cut=True),dict(floors=(10,.1,.05)),dict(floors=(35,1,.15))]:
        a=Model(**args)
        short(args,a,a.fit(q0)[1])
    for mode in ('va','ta','tv','a','v','t'):
        c,q=m.fit(q0,mode=mode)
        print(mode,c)
        short(mode,m,q)
    for s in m.all:
        t=(s.t-1000)/yr
        for deg in (1,2,3):
            if s==m.A:
                X=np.column_stack([v*t**j for v in (m.sn,m.cs) for j in range(2,deg+2)])
            else:X=np.column_stack([t**j for j in range(1+int(s==m.T),deg+1+int(s==m.T))])
            print('trend',len(t),deg,s.trend(X)[0])
    t=m.V.t
    v=m.V.trend(np.c_[t,t*t,np.sin(t*tau/pin),np.cos(t*tau/pin)])
    print('inner',v)
    print('max residuals',[(max(abs(r)),np.std(r*s.s)) for s,(a,r) in zip(m.all,m.compute(q0)[1])])
def profile():
    grid=np.unique(np.r_[np.arange(3,10,.5),np.arange(10,17,.25),np.arange(17,26),30,40,60,100])
    out=[]
    rng=np.random.default_rng(540)
    for branch in [grid[grid<=11.5][::-1],grid[grid>11.5]]:
        init=q0.copy()
        for p in branch:
            init[0]=p
            sols=[m.fit(init,True)]
            for j in range(5):
                x=np.r_[p,rng.uniform(.05,.8),rng.uniform(-3,3,2),rng.uniform(-.97,.2),rng.uniform(-3,3)]
                sols.append(m.fit(x,True,n=80))
            cost,init=min(sols,key=lambda z:z[0])
            out.append(m.detail(init))
    write('profile',sorted(out,key=lambda a:a['year']))
    for r in sorted(out,key=lambda a:a['year']):
        if r['year']%1==0:print('profile',*[round(float(r[k]),3) for k in ['year','chi','e','inc','m3','mEB','pairLight','muE','muN']])
def bootstrap():
    rng=np.random.default_rng(468)
    out=[]
    for j in range(350):
        a=Model()
        for s in a.all:
            # independent sector and Gaia visit-date weights
            group=np.round(s.t/10) if s!=a.T else np.repeat(np.arange(7),2)
            uniq,index=np.unique(group,return_inverse=True)
            wt=rng.exponential(size=len(uniq))[index]
            s.__init__(s.t,s.y,s.s/np.sqrt(wt),s.X)
        q=a.fit(q0)[1]
        out.append(a.detail(q))
    write('resample',out)
    for k in ('year','e','inc','m3','mEB','pairLight','muE','muN','plx','v27','K','delay','sky'):
        print(k,np.round(np.percentile([r[k] for r in out],[2.5,16,50,84,97.5]),3))
if __name__=='__main__':stress();profile();bootstrap()
