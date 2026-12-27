"""Refit eclipses with two soft edges and local background polynomials."""
from r2_common import *
from scipy.optimize import least_squares
from detect import detect,ephemeris

def fit(x,y,e,exponent,depth,degree):
    # Half-depth half-width as unit, choose edge slope by the initial shape.
    n=degree+1
    a=max(1.45,.69*exponent)
    noise=max(np.median(e),depth*.025)
    poly=np.vander(x,n,increasing=True)
    def model(v,jac=False):
        dep,mu,hw=v[n:]
        l=np.tanh(a*(x-mu+hw))
        r=np.tanh(a*(x-mu-hw))
        shape=(l-r)/2
        if jac:
            return np.column_stack([poly,-shape,dep*a*(r*r-l*l)/2,-dep*a*(2-l*l-r*r)/2])
        return poly@v[:n]-dep*shape-y
    v=np.r_[np.median(y[abs(x)>1.65]),np.zeros(n-1),depth,0.,1.]
    sol=least_squares(model,v,jac=lambda p:model(p,True),loss='soft_l1',f_scale=noise,
                      max_nfev=60)
    if not sol.success:return
    dep,mu,hw=sol.x[n:]
    if dep<=0 or not .45<hw<1.6 or abs(mu)>.8:return
    sig=max(np.median(e),mad(sol.fun))
    cov=np.linalg.pinv(sol.jac.T@sol.jac)*sig**2
    if dep<5*np.sqrt(cov[n,n]) or np.sqrt(cov[n+1,n+1])>.18:return
    return mu,np.sqrt(cov[n+1,n+1]),dep,hw,sol.x[1]

def refit(tic):
    d=diag[tic];p=d['period'];records=[];signals=[]
    for j,(t,y,e) in data(tic).items():
        for k in 'ps':
            if not d[k]:continue
            offset=d[k]
            w=p*d[k+'_hwhm'];dep=d[k+'_depth'];ex=d[k+'_exponent']
            origin=offset
            if tic=='167692429':
                hits=ev[tic,j,k]
                if not hits:continue
                origin=np.median([tc-n*p for n,tc,_ in hits])
                w=.080 if k=='p' else .112
                ex=2.4
                u=abs((t-origin+.5*p)%p-.5*p)/w
                dep=np.median(y[(u>2)&(u<3)])-np.median(y[u<.4])
            phase=((t-origin)/p+.5)%1-.5
            if k=='p':
                # Independent of the in-eclipse shape, a flux contrast at quadrature.
                left=y[(phase>-.30)&(phase<-.20)]
                right=y[(phase>.20)&(phase<.30)]
                contrast=np.median(right)-np.median(left) if min(len(left),len(right))>10 else np.nan
                signals.append(dict(tic=tic,sector=j,quad_diff=contrast))
            for cycle in range(int(np.ceil((t[0]-origin)/p)),int(np.floor((t[-1]-origin)/p))+1):
                mid=origin+p*cycle
                lo,hi=np.searchsorted(t,[mid-3.1*w,mid+3.1*w])
                x=(t[lo:hi]-mid)/w
                if len(x)<20 or x[0]>-1.9 or x[-1]<1.9:continue
                if any(np.sum(abs(x-z)<.4)<max(3,.38*w*720) for z in [-1,1]):continue
                for degree in (1,3):
                    fitval=fit(x,y[lo:hi],e[lo:hi],ex,dep,degree)
                    if fitval is None:continue
                    mu,sig,dip,hw,slope=fitval
                    records.append(dict(tic=tic,type=k,sector=j,degree=degree,cycle=cycle,
                          time_btjd=mid+mu*w,err_seconds=sig*w*DAY,depth=dip,
                          hwhm_d=hw*w,slope=slope,oc_seconds=(mid+mu*w-offset-p*cycle)*DAY))
    return records,signals

def alt_times(tic,recs,degree):
    d=diag[tic];p=d['period'];rows=[]
    for j in sorted(obs[tic]):
        for k in 'ps':
            a=[r for r in recs if r['type']==k and r['sector']==j and r['degree']==degree]
            if not a:continue
            c,t,y,e=np.array([[r[key] for r in a] for key in ['cycle','time_btjd','oc_seconds','err_seconds']])
            good=(abs(y-np.median(y))<=4.5*max(mad(y),np.median(e)))
            n=good.sum()
            err=max(np.sqrt(np.sum(e[good]**2))/n,np.std(y[good])/np.sqrt(max(1,n-1)))
            rows.append(dict(tic=tic,degree=degree,type=k,sector=j,cycle=np.mean(c[good]),time_btjd=np.mean(t[good]),n_eclipses=n,err_seconds=err))
    eph=ephemeris(rows,pilot[tic])
    st=detect(rows,eph['period'])
    return rows,dict(tic=tic,degree=degree,**eph,**st)
if __name__=='__main__':
    events=[];signals=[];alt=[];tests=[]
    with ProcessPoolExecutor(5) as pool:
        for tic,(rec,sig) in zip(tics,pool.map(refit,tics)):
            events.extend(rec);signals.extend(sig)
            for degree in [1,3]:
                tm,test=alt_times(tic,rec,degree)
                alt.extend(tm);tests.append(test)
            print(tic,len(rec),flush=True)
    for name,rows in [('events',events),('contrast',signals),('refits',alt),('tests',tests)]:
        save('r2_'+name+'.csv',rows)
