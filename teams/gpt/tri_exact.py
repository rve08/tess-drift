from tri_orbit import *
def main(tic,use):
    P,pars,sec,b,t,y,e,base=groups(tic)
    sources=[series(tic,s) for s in use];sources=[a for a in sources if len(a[0])>10]
    mats=[mod(t1,P) for t1,y1,e1 in sources]
    def deltas(t,q):
        p,e,m=q[:3]
        x,z=geo(t,1/p,e,m)
        return q[3:11].reshape(2,4)@np.array([np.ones(len(t)),(t-2000)/1000,x,z])
    def resid(q,take=True,mask=None):
        d=deltas(t,q)
        rr=(d[b.astype(int),np.arange(len(t))]-y)/e
        out=[rr if mask is None else rr[mask]]
        for k,((t1,y1,e1),X) in enumerate(zip(sources,mats)):
            z=q[11+13*k:24+13*k]
            waves=wave(t1,pars,P,deltas(t1,q))
            v=(X@z[:9]+z[9:]@waves-y1)/e1
            out.extend([v,z[1:9]/.008,(z[9:]-1)/.23])
        return np.concatenate(out)
    modes=np.loadtxt('tri_'+tic+'_'+use+'_modes.csv',delimiter=',',ndmin=2)
    seen=[];results=[]
    for row in modes:
        if len(seen)>=8:break
        if any(abs(row[0]/a-1)<.01 for a in seen):continue
        seen.append(row[0])
        init=np.r_[row[:3],row[5:],np.tile(np.r_[1,np.zeros(8),np.ones(4)],len(sources))]
        def fit(q,mask=None):
            low=np.full(len(q),-np.inf);hi=-low
            low[:2]=max(99,row[0]*.89),0;hi[:2]=min(6100,row[0]*1.11),.92
            f=least_squares(lambda v:resid(v,mask=mask),q,x_scale='jac',bounds=(low,hi),max_nfev=150,loss='soft_l1',f_scale=2.5)
            return f
        f=fit(init)
        if not f.success:
            print('nonconvergence',row[0]);continue
        sem=np.linalg.pinv(f.jac.T@f.jac)[0,0]**.5
        print('mode',np.round([row[0],f.x[0],sem,f.x[1],2*f.cost,np.sum(f.fun**2),np.sum(f.fun[:len(t)]**2)],3),flush=True)
        results.append([2*f.cost,*f.x])
        if len(seen)==1:
            for j in np.unique(sec):
                g=fit(f.x,sec!=j)
                print('omit',j,round(g.x[0],3),g.success)
            for i,(t1,y1,e1) in enumerate(sources):
                u=wave(t1,pars,P,deltas(t1,f.x))
                z=f.x[11+i*13:24+i*13]
                print('depths',np.round(z[9:],3),'rms',round(mad(mats[i]@z[:9]+z[9:]@u-y1),4))
    np.savetxt('tri_'+tic+'_'+use+'_exact.csv',results,delimiter=',')
if __name__=='__main__':main(*sys.argv[1:])
