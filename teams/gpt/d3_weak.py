"""Exploratory held-out wavelengths. Use only a different star's template."""
from d3_lines import *
from scipy.ndimage import gaussian_filter1d
cc=299792.458
def rest(w,y,f):
    return np.array([np.interp(w*(1+u/cc),w,h) for h,u in zip(f,y)])
def clean(f):
    b=np.where(np.isfinite(f),f,1)
    return b-gaussian_filter1d(b,6,axis=-1)
def weak(t,control,sign,gamma):
    x,y,s,w,f=extract(t)
    _,r,_,_,fs=extract(control)
    template=np.nanmedian(rest(w,r,fs),axis=0)
    template=np.nan_to_num(template,nan=1.)
    z=sample(t,True);o=orbit(t)
    sol=fit(t,z,o);P,T=init(t)
    L,V,M,S=shapes(x,o,P)
    th=tau*(x-sign*L/D-T)/(P*(1+sol[5]/D/1000))
    good=(s<8)
    x,y,s,f,V,th=x[good],y[good],s[good],f[good],V[good]*sign,th[good]
    Y=rest(w,y,f)
    avg=np.nanmedian(Y,axis=0)
    U=Y-avg
    # trim cosmic rays and noisy ends, mask Ca and wavelengths with missing data
    valid=(w>847)&(w<869)&(np.min(abs(w[:,None]-[850.035,854.444,866.452]),axis=1)>.90)&(np.isfinite(U).mean(0)>.94)
    basis=clean(np.nan_to_num(avg,nan=1))
    X=np.stack([basis,np.gradient(basis),np.gradient(np.gradient(basis)),np.ones(len(w))],axis=1)[valid]
    U=np.nan_to_num(U)
    sigma=np.maximum(.005,np.median(abs(U[:,valid]),axis=1)*1.48)
    W=1/np.maximum(np.median(sigma)*.5,sigma)
    def proj(f):
        y=clean(f)[:,valid]*W[:,None]
        y-=y@np.linalg.pinv(X).T@X.T
        y-=np.outer(W,W@y)/(W@W)
        return y
    obs=proj(np.clip(U,-4*sigma[:,None],4*sigma[:,None]))
    q=frac(t,o)
    def guess(v):return proj(rest(w,-v, np.tile(template,(len(v),1))))
    def measure(v):
        Z=guess(v)
        c=(Z*obs).sum()/(Z*Z).sum()
        jk=((Z*obs).sum()-(Z*obs).sum(1))/((Z*Z).sum()-(Z*Z).sum(1))
        return c,jk.std()*np.sqrt(len(y)-1),c*np.linalg.norm(Z)
    grid=np.arange(-5,5.01,.2)
    B=[measure(gamma+j*V-y) for j in grid]
    alt=[measure(gamma+V+amp*np.sin(th)-y) for amp in np.arange(60,221,5)]
    out=measure(gamma-(1-q)/q*V-y)
    print(t,valid.sum(),'best coefficient',grid[np.argmax(np.array(B)[:,2])].round(1),'nominal scale/err/score',np.round(out,4),'stationary',np.round(measure(gamma-y),4),'inner secondary best K',60+5*np.argmax(np.array(alt)[:,2]),np.round(max(alt,key=lambda x:x[2]),4))
weak('244685313','265613590',-1,-21.05)
weak('55253556','265613590',-1,50.7)
weak('265613590','244685313',1,-9.3)
