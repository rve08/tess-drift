"""Direct checks of time-correlated residuals in different stars and sky background."""
from r3_dips import *
def detail(tic,s,tc,dt):
    t,y,u=data(tic)[s]
    p=float(inner[tic]['period'])
    keep=mask(tic,s,t)
    a,b,c=raw(tic,s,t)
    r=residual(t,y,p);v=residual(t,a,p)
    q=abs(t-tc)<dt/1440*1.5
    ok=q&keep
    print(tic,'n',sum(ok),'span',t[ok][[0,-1]],'max gap',max(np.diff(t[q])),'corr bkg',round(np.corrcoef(r[ok],b[ok])[0,1],3))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        for col in [r,v,b]:
            print(np.round([np.nanmedian(col[keep&(abs((t-tc)*1440/dt-i)<.125)]) for i in np.arange(-1.375,1.5,.25)],2))
    return t[ok],r[ok]
def edge():
    out=[]
    for tid in inner:
        if (tid,77) not in obs or not inner[tid]['s']:continue
        with np.load(base/'cache'/'clean'/(tid+'.npz')) as file:
            if '77' not in file:continue
            t,y,u=file['77']
        near=np.flatnonzero((t>3417.1)&(t<3417.25))
        if not len(near):continue
        keep=mask(tid,77,t);ix=near[:10];jx=near[20:40]
        if len(jx)<16 or not np.all(keep[np.r_[ix,jx]]):continue
        a,b,c=raw(tid,77,t)
        p=float(inner[tid]['period'])
        def trend(z):
            v=residual(t,z,p)
            return np.median(v[ix])-np.median(v[jx])
        out.append(dict(tic=tid,start=t[ix[0]],pdc=trend(y),sap=trend(a),bg=np.median(b[ix])-np.median(b[jx])))
    print('edge',len(out),sum(r['pdc']<0 for r in out),sum(r['sap']<0 for r in out))
    save('r3_edge.csv',out)
if __name__=='__main__':
    for s,tc,dt,keys in [(16,1739.06,360,[TICS[0],TICS[1]]),(8,1541.108,120,[TICS[3],TICS[4]]),(3,1392.664,120,[TICS[-1]]),(64,3054.668,720,[TICS[5]])]:
        a=[detail(tic,s,tc,dt) for tic in keys]
        if len(a)>1:
            t,r=a[0];u,v=a[1]
            sel=(abs(t-tc)<dt/1440*1.5)&(np.min(abs(t[:,None]-u),axis=1)<.002)
            print('r',np.corrcoef(r[sel],np.interp(t[sel],u,v))[0,1],sum(sel))
    edge()
