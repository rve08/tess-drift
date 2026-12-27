from laps68_peaks import *
from scipy.optimize import minimize_scalar
if __name__=='__main__':
    out=[]
    for i,r in enumerate(rows):
        if r['A']!='fast_only' and i not in (23,61,150,19,39,93,158):continue
        s=r['source_id'];p,n=map(float,(r['P'],r['N']))
        t,y,a,k=np.load(D/('audit'+s+'.npy')).T
        if i in [19,23,39,61,85,110,150,158]:
            center={19:n,23:5.533,39:n,61:p*4/3,85:4*p,110:p*5/4,150:n,158:n}[i]
            grid=center+np.arange(-60,61)*center*.014/np.ptp(t)
            q=[fold(t,y,u) for u in grid];best=grid[np.argmax(q)]
            print(i,round(best,7),np.round([max(q),fold(t,y,best*.5),fold(t,y,best*2),fold(t,y,center)],4))
            if i in [85,110]:
                for f in [p,best,p/4]:
                    ph=(t%f/f*48).astype(int)
                    print(round(f,6),np.rint([1000*np.median(y[ph==h]) for h in range(48)]).astype(int))
        if r['A']!='fast_only':continue
        w=np.array([mad(y[k==j]) for j in np.unique(k)])
        sel=np.isin(k,np.unique(k)[w<max(.05,w.min()*3)])
        if not sel.any():sel=k>0
        t,y,a=t[sel],y[sel],a[sel]
        fs=[.25,1/3,.5,2/3,.75,.8,1,1.25,4/3,1.5,2,2.5,3,4,5]
        vals=[fold(t,y,p*f) for f in fs];idx=np.argmax(vals)
        if max(vals)-vals[6]>.055 or max(vals)<.3:print('review',i,r['tic'],fs[idx],np.round([max(vals),vals[6],fold(t,a,p)],4))
        out.append(dict(tic=r['tic'],source_id=s,P_EB=p,P_NSS=n,clean_cv=vals[6],best_ratio=fs[idx],best_cv=max(vals),finding={60:'double EB',110:'5/4 of EB',85:'noisy'}.get(i,'no clear replacement')))
    save('laps68_fast.csv',out)
