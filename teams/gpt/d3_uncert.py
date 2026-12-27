from d3_fit import *
from scipy.stats import norm
rng=np.random.default_rng(1326)
def draws(t,n,diag=False):
    g=nss[t]
    assert g['bit_index']=='8191'
    corr=np.eye(12)
    corr[np.tril_indices(12,-1)]=np.fromstring(g['correlations'][1:-1],sep=',')
    corr+=np.tril(corr,-1).T
    keys=['period','eccentricity','t_periastron','arg_periastron','inclination','semi_major_axis','parallax']
    ix=[10,9,11,6,8,5,2]
    sg=np.array([float(g[k+'_error']) for k in keys])
    a=np.array([float(g[k]) for k in keys])
    y=rng.normal(size=(n,7))
    if not diag:y=y@np.linalg.cholesky(corr[np.ix_(ix,ix)]).T
    x=(a+y*sg).T
    x[0]*=1-1.550519768e-8
    x[2]+=orbit(t)[2]-a[2]
    x[3:5]=np.radians(x[3:5])
    x[5]/=x[6]
    return x[:6]
def grid(t,z,o,q,node=0,i1=np.pi/2):
    # Project the inner normal into the outer orbital plane.
    h=np.sin(node)*np.sin(i1)
    j=np.cos(i1)*np.sin(o[4])-np.sin(i1)*np.cos(node)*np.cos(o[4])
    x,y,s,sec,k,H=z
    G,_,M,S=shapes(x[:,None],o,init(t)[0])
    dyn=q*((2/3-h*h-j*j)*M+.5*(S*np.exp(2j*o[3])*(j+1j*h)**2).imag)
    C=H@G
    Z=H@(y[:,None]-dyn)
    norm=np.sum(C*C,axis=0)
    beta=np.sum(Z*C,axis=0)/norm
    score=np.sum((Z-C*beta)**2,axis=0)
    return beta,1/np.sqrt(norm),score
def mc(t,raw):
    z=sample(t,raw)
    exact=orbit(t)
    X,Y,_,sec,ty,H=z
    x0=fit(t,z)
    scale=max(1,np.sqrt(x0[2]/(len(X)-4)))
    sg=np.sign(x0[0])
    n=4096
    massfrac=frac(t,exact)
    print(t,'sap' if raw else 'main','chi-dof scale',round(scale,3))
    for diag in [False,True]:
        o=draws(t,n,diag)
        beta,se,stat=grid(t,z,o,massfrac,0,o[4])
        print('flat',diag,np.percentile(sg*beta+rng.normal(size=n)*se*scale,[2.5,16,50,84,97.5]).round(3))
    # vary node, inner inclination, mass and the orbit, account for phase misfit
    out=[]
    for j in range(6):
        o=draws(t,n,j%2==1)
        mb0=rng.uniform(1.4,2.4,n) if t!='244685313' else rng.uniform(1.7,3,n)
        node=rng.uniform(-np.pi,np.pi,n)
        inc=rng.uniform(82,98,n)*np.pi/180
        ratio=np.ones(n)
        for rep in range(3):
            massf=(o[5]*ratio)**3/(o[0]/365.25)**2
            q=np.full(n,.33)
            for _ in range(7):q-=(q**3*mb0-(1-q)*massf)/(3*q**2*mb0+massf)
            beta,se,stat=grid(t,z,o,q,node,inc)
            ratio=sg*beta
        out.append(np.c_[ratio,se*scale,stat/scale**2,mb0,node,inc,q,o[5],o[0]])
    ratio,se,score,mb0,node,inc,q,aa,p=np.vstack(out).T
    weights=np.exp(-.5*(score-score.min()))
    k=rng.choice(len(score),size=20000,p=weights/weights.sum())
    r=ratio[k]+rng.normal(size=len(k))*se[k]
    f=(aa[k]*r)**3/(p[k]/365.25)**2
    m=q[k]*mb0[k]/(1-q[k])
    for _ in range(6):m-=(m**3-f*(mb0[k]+m)**2)/(3*m*m-2*f*(mb0[k]+m))
    Q=m/(m+mb0[k]); light=Q*(1-1/r); reverse=Q*(1+1/r)
    print('eff',round(weights.sum()**2/(weights@weights)),'min chi',round(score.min(),2))
    for name,val in [('ratio',r),('mass',m),('light',light),('reverse',reverse)]:
        print(name,np.percentile(val,[2.5,16,50,84,97.5]).round(3))
    # null with exactly same freedom (fixed orbital shape, fitted size, no tuning Gaia)
    for grav in [False,True]:
        p=rng.uniform(300,2200,5000)
        e=rng.uniform(0,.65,len(p))
        trial=np.array([p,e,rng.uniform(0,p),rng.uniform(0,tau,len(p)),np.full(len(p),exact[4]),np.full(len(p),exact[5])])
        useq=massfrac if grav else 0
        beta,se,stat=grid(t,z,trial,useq,0,trial[4])
        true=fit(t,z,q=useq)
        print('random',grav,sum(stat<=true[2]),len(p),'chi',round(true[2],2),'min fake',round(stat.min(),2))
    # sector residuals for both eclipse types
    L,_,M,S=shapes(X,exact,init(t)[0])
    Z=np.c_[X*0+1,(X-2700)/1000,ty]
    y0=Y-L*x0[0]-M*massfrac*2/3
    A=Z/z[2][:,None]
    res=y0-Z@np.linalg.lstsq(A,y0/z[2],rcond=None)[0]
    print('residual medians',[(int(u),*[round(float(np.median(res[(sec==u)&(ty==i)]))) for i in [0,1]]) for u in np.unique(sec)])
if __name__=='__main__':
    for t in sid:
        for raw in [False,True]:mc(t,raw)
