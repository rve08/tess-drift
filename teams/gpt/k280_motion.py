from k280_tests import *
ty=read('tycho')[0]
tg=read('tgas_source')[0]
dr=read('gaia_source')[0]
def field(r,*ks):return np.array([float(r[k]) for k in ks])
def offset(r):return (field(r,'ra','dec')-field(dr,'ra','dec'))*3600000*np.array([np.cos(np.radians(float(dr['dec']))),1])
def cov(e,c):return np.outer(e,e)*np.array([[1,c],[c,1]])
def motion(q):
    sh,sol=m.compute(q)
    h=sol[2][0]
    b=m.A.b@((m.A.y-h*sh[2])/m.A.s)
    mu=b[3:5]
    t0=2451545.-2457000+15*yr
    def pos(t):
        return b[:2]+mu*(t-1000)/yr+h*np.array(geo(t,q)[2:])
    dt=25-field(ty,'ep_ra1990','ep_de1990')
    priorpos=np.array([pos(t0-dt[j]*yr)[j] for j in (0,1)])
    obs=offset(ty)
    sigma=field(ty,'e_ra_deg','e_de_deg')
    long=(pos(t0)-priorpos)/dt
    raw=(offset(tg)-obs)/dt
    Cov=cov(field(tg,'pmra_error','pmdec_error'),float(tg['pmra_pmdec_corr']))
    obsPM=field(tg,'pmra','pmdec')
    # Project synthetic 14-month Gaia arc through actual DR4 scan directions for that span.
    t=m.A.t
    sel=t<272
    X=m.A.X[sel].copy()
    X[:,3:5]=X[:,:2]*((t[sel]-t0)/yr)[:,None]
    sim=m.A.X@b+h*sh[2]
    arc=np.linalg.lstsq(X,sim[sel],rcond=None)[0]
    # approximate 2D proper motion posterior using reported TGAS covariance and Tycho influence
    priorcov=cov(sigma/dt,float(ty['corr']))
    expect=arc[3:]+Cov@np.linalg.solve(priorcov,long-arc[3:])
    print('positions',pos(t0),offset(tg),priorpos,obs,(obs-priorpos)/sigma,'n',sel.sum())
    print('Tycho to TGAS',raw,sigma/dt,'pred',long,'Gaia arc',arc,'weighted',expect)
    for pred in (mu,long,arc[3:],expect):
        z=obsPM-pred
        print('pred',pred,'component z',z/np.sqrt(np.diag(Cov)),'mahal',np.sqrt(z@np.linalg.solve(Cov,z)))
if __name__=='__main__':motion(q0)
