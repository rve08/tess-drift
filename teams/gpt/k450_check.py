from k450_ground import *
def split(tag,rows):
    t,y,k=prep(rows,tag);x=phase(t)
    rng=np.random.default_rng(450);out=[]
    for a in [t<=np.mean([t.min(),t.max()]),t>np.mean([t.min(),t.max()])]:
        z=t[a];v=y[a];u=k[a];days,j=np.unique(np.floor(z+.5),return_inverse=True)
        M=(u[:,None]==np.unique(u)).astype(float);n=M.shape[1];xx=phase(z)
        q=fit(z,v,u)
        def fun(q):
            prof=np.exp(-np.log(2)*abs(2*(xx-q[2:4])/q[4:6])**3.25)
            return M@q[6:]+prof@q[:2]-v
        # Allow centre and both widths to follow the data. Use a cluster sandwich on each half.
        s=.018 if tag=='g' else .04
        f=least_squares(fun,np.r_[q,np.zeros(n)],loss='soft_l1',f_scale=s,bounds=(np.r_[-.05,-.05,-.08,-.08,.06,.06,np.full(n,-.15)],np.r_[.4,.4,.08,.08,.32,.32,np.full(n,.15)]))
        J=f.jac
        r=f.fun
        infl=(J@np.linalg.pinv(J.T@J))*((1+(r/s)**2)**.25*r)[:,None]
        sums=np.zeros((len(days),len(f.x)));np.add.at(sums,j,infl)
        out.append((f.x,sums.T@sums))
    (p,c),(q,d)=out
    print(tag,'late-early',np.round(q-p,5),'cluster errors',np.round(np.diag(c+d)**.5,5))
    for camera in np.unique(k):
        a=(k==camera)&(abs(x).min(axis=1)>.25)
        b=t<(t.max()+t.min())/2
        print(tag,camera,'out of eclipse change',round(np.median(y[a&b])-np.median(y[a&~b]),5))
def rebin():
    for k,file,v in products(tic):
        sec=k[1];d=fits.getdata(file,1);t=d.TIME.astype(float);y=d.SAP_FLUX.astype(float)
        if sec in [99,100,101]:
            from repair_qlp import corrected
            t=corrected(file,sec,d)
        j=np.isfinite(t+y)&(d.QUALITY==0)&(y>0);t=t[j];y=y[j]
        b=np.rint((t-min(t))/np.median(np.diff(t))).astype(int)//round(1/48/np.median(np.diff(t)))
        u=np.bincount(b);sel=u==round(1/48/np.median(np.diff(t)))
        t,y=[np.bincount(b,weights=a)[sel]/u[sel] for a in (t,y)]
        widths=[]
        for ep,p,w,h in clk:
            a=[]
            for n in np.unique(np.rint((t-ep)/p)):
                r=fit_event(t,y,1/48,ep+p*n)
                if r:a.append(1440*r[1])
            widths.append([len(a),round(float(np.median(a)),2)])
        print('rebinned',sec,widths)
if __name__=='__main__':
    from k450_tess import fit as fit_event
    rows=old()+new()
    for tag in ['old0','old2','g']:split(tag,rows)
    rebin()
