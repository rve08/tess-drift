from tri_orbit import *
def profile(tic,use,claim):
    a=combine(tic,use)
    job=Search(a)
    for p in [claim*.9,claim*.95,claim,claim*1.05,claim*1.1]:
        g=np.array([[1/p,e,m] for e in [0,.3,.5,.7,.8,.9] for m in np.arange(60)*tau/60])
        z=job.score(g);mm=[]
        for i in np.argsort(-z)[:12]:
            def chi(q):return job.base-job.score(np.array([[1/p,*q]]))[0]
            m=minimize(chi,g[i,1:],bounds=[(0,.9),(None,None)],method='Nelder-Mead')
            mm.append(m.fun)
        print(p,round(min(mm),2))
    t=np.array(a[:,1]);print('span',np.ptp(t),t.min(),t.max())
if __name__=='__main__':
    tau=np.pi*2
    profile(*sys.argv[1:3],float(sys.argv[3]))
