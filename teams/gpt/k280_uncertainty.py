from k280_physical import *
rng=np.random.default_rng(4130)
out=[]
for j in range(300):
    a=Model(ffi=True,inner=True)
    for s in a.all:
        group=np.round(s.t/10) if s!=a.T else np.repeat(np.arange(8),2)
        uniq,index=np.unique(group,return_inverse=True)
        wt=rng.exponential(size=len(uniq))[index]
        s.__init__(s.t,s.y,s.s/np.sqrt(wt),s.X)
    for phot in ['shape','actual']:
        f=Physical(a,phot=phot)
        b=f.fit()
        if not b.success:raise RuntimeError(j)
        out.append(dict(phot=phot,trial=j,**f.d))
write('uncertainty',out)
for phot in ['shape','actual']:
    print(phot)
    for k in ('year','e','inc','delay','K','plx','pairLight','m3','mEB'):
        print(k,np.round(np.percentile([r[k] for r in out if r['phot']==phot],[2.5,16,50,84,97.5]),3))
