"""DR4 Orbital covariance order from the ESA bit_index table, mask 8191."""
from r3_check import *
from r3_geometry import aout,a1,a2,R1,R2,R3,inner_sep
def gauss(r):
    assert r['bit_index']=='8191'
    corr=np.eye(12)
    corr[np.tril_indices(12,-1)]=np.fromstring(r['correlations'][1:-1],sep=',')
    corr+=np.tril(corr,-1).T
    ix=[10,9,11,6,8]
    keys=['period','eccentricity','t_periastron','arg_periastron','inclination']
    sd=np.array([float(r[k+'_error']) for k in keys])
    mu=np.array([*ephem(r),float(r['arg_periastron']),float(r['inclination'])])
    return mu,sd[:,None]*np.linalg.cholesky(corr[np.ix_(ix,ix)])
def combined(tic):
    mu,L=gauss(outer[tic])
    m=Model(tic,tic=='256368884')
    def compute(z,show=False):
        p,e,t0,w,i=mu+L@z
        E=kepler(TAU*((m.ts*m.span+m.epoch-t0)/p),e)
        b=m.project(m.average(np.sin(np.deg2rad(w))*np.cos(E)+np.cos(np.deg2rad(w))*np.sqrt(1-e*e)*np.sin(E)))
        k=m.z@b/(b@b)
        res=m.z-b*k
        if show:print(tic,'nom',np.round(compute(np.zeros(5))@compute(np.zeros(5)),2),'adj',round(res@res,3),'+',round(z@z,3),np.round(mu+L@z,4),round(k,3))
        return np.r_[res,z]
    z=least_squares(compute,np.zeros(5),bounds=(-5,5)).x
    compute(z,True)
def conj(p,e,tp,w,i,side,n):
    # Minimum projected separation close to 90 or 270 deg.
    w=np.deg2rad(w);cosi=np.cos(np.deg2rad(i))
    v=np.deg2rad(side)-w
    start=v.copy()
    for _ in range(5):
        d=v-start
        v-=e*np.sin(v)/(1+e*np.cos(v))*(np.sin(d)**2+(cosi*np.cos(d))**2)/(1-cosi**2)+np.sin(d)*np.cos(d)
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
    t=tp+p*(n+(E-e*np.sin(E))/TAU)
    rho=aout*(1-e*np.cos(E))*np.hypot(np.cos(v+w),np.sin(v+w)*cosi)
    return t,rho
if __name__=='__main__':
    for tic in TICS:
        if tic in outer:combined(tic)
    mu,L=gauss(outer[TICS[0]])
    from measure import data
    from r3_dips import mask
    tt,y,u=data(TICS[0])[77]; good=mask(TICS[0],77,tt)
    draws=mu[:,None]+L@np.random.default_rng(59).normal(size=(5,100000))
    for side in [90,270]:
        t,r=conj(*draws,side,8)
        j=tt.searchsorted(t).clip(1,len(tt)-1)
        seen=(tt[j]-tt[j-1]<.003)&(t>=tt[0])&(t<=tt[-1])
        print(side,np.percentile(t,[2.5,16,50,84,97.5]),np.percentile(r,[16,50,84]),seen.mean(),(good[j]&seen).mean())
        for rc in [.15,.21,.45]:
            print('rc',rc,'any A/B',np.mean(r<=a1+R1+rc),np.mean(r<=a2+R2+rc))
