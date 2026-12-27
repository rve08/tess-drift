from pathlib import Path
import json, numpy as np
ROOT=Path(__file__).resolve().parent
P=0.25804628
s19=np.genfromtxt(ROOT.parent/'gpt/contact_19.csv',delimiter=',',names=True); s59=np.genfromtxt(ROOT.parent/'gpt/contact_59.csv',delimiter=',',names=True)
t19,f19=np.asarray(s19['btjd'],float),np.asarray(s19['r15'],float); keep=~((t19>=1818.55)&(t19<=1819.80)); t19,f19=t19[keep],f19[keep]
t59,f59=np.asarray(s59['btjd'],float),np.asarray(s59['r15'],float)
out={}
for name,t,f in [('s19',t19,f19),('s59',t59,f59)]:
    y=f/np.mean(f); tc=(t-np.mean(t))/(0.5*(t.max()-t.min())); ph=(t/P)%1
    X=[np.ones_like(tc),tc,tc**2,tc**3]
    for k in range(1,13):
        w=2*np.pi*k*ph; X += [np.cos(w),np.sin(w)]
    X=np.column_stack(X); c,*_=np.linalg.lstsq(X,y,rcond=None); res=y-X@c; sig2=np.sum(res**2)/(len(y)-X.shape[1])
    cov=sig2*np.linalg.pinv(X.T@X)
    grid=np.linspace(0,1,20000,endpoint=False); mg=np.full_like(grid,c[0])
    for k in range(1,13):
        w=2*np.pi*k*grid; mg += c[4+2*(k-1)]*np.cos(w)+c[5+2*(k-1)]*np.sin(w)
    imin=int(np.argmin(mg)); phmin=float(grid[imin]); cshift=c.copy()
    # Function for model at phase relative to primary minimum: x phase absolute = grid; shift indexing
    # Evaluate at arbitrary phase p relative to primary min => absolute map p+phmin
    def vals(p):
        p=np.asarray(p); val=c[0].copy() if np.ndim(p)==0 else np.full_like(p,c[0])
        for k in range(1,13):
            w=2*np.pi*k*((p+phmin)%1)
            val=val+c[4+2*(k-1)]*np.cos(w)+c[5+2*(k-1)]*np.sin(w)
        return val
    # gradient of primary-vs-opposite difference with respect to c (evaluate at minima from grid)
    # min near 0 at phmin; opposite near phmin+.5
    p_abs=np.array([grid[imin],(grid[imin]+0.5)%1])
    # derivative wrt coefficients for vals at these phases (no poly baseline)
    J=[]
    for p in p_abs:
        row=[1.0]
        for k in range(1,13):
            w=2*np.pi*k*p; row += [np.cos(w),np.sin(w)]
        J.append(row)
    J=np.array(J)
    # full design rows include poly zeros at center time? Polynomial at phase-min evaluation should be at average time (tc=0), so only intercept included. J doesn't include poly; c[1:4] do not contribute at tc=0. Build full gradient cov zero for poly but J has intercept then harmonic coefficients; covariance submatrix indices [0,4:].
    csub=np.r_[c[0],c[4:]]
    idx=np.r_[0,np.arange(4,28)]
    covsub=cov[np.ix_(idx,idx)]; Jsub=J
    diff=float(Jsub[0]@csub-Jsub[1]@csub)  # sign depending ordering
    # recompute true values
    val=np.array([vals(0.0),vals(0.5)]); d=float(val[0]-val[1]); grad=Jsub[0]-Jsub[1]; err=float(np.sqrt(grad@covsub@grad))
    pmin=float(np.min(mg)); pmax=float(np.max(mg)); ptp=pmax-pmin
    fracs={}
    for frac in [0.01,0.02,0.05,0.1]:
        fracs[str(frac)]=float(np.mean(mg>=pmax-frac*ptp))
    # curvature at maximum: fit quadratic around max (phase width +/-0.03)
    imax=int(np.argmax(mg)); pmaxph=float(grid[imax]); sel=np.abs(((grid-pmaxph+0.5)%1)-0.5)<0.03
    xx=((grid[sel]-pmaxph+0.5)%1)-0.5; yy=mg[sel]-pmax
    coef=np.polyfit(xx,yy,2); curv=float(2*coef[0])  # d2F/dphase2
    out[name]=dict(phmin=phmin,min_primary=float(val[0]),min_secondary=float(val[1]),diff_primary_minus_secondary=d,diff_formal_err=err,diff_sigma=abs(d)/err,ptp=float(ptp),max=float(pmax),
                   flat_fraction_at_fraction_of_ptp=fracs,max_curvature=curv,max_curvature_over_ptp=curv/ptp)
    print(name,out[name])
(ROOT/'contact_shape_signs.json').write_text(json.dumps(out,indent=2))
