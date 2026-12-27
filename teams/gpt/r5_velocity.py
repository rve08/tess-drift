"""Cross-validate outer velocities, allowing arbitrary inner coefficients. Look for wrong phases and aliases."""
from r5_external import *
from scipy.optimize import least_squares
def study(tic):
    t,y,err=rvdata(tic)
    m=Fit(tic,combined(tic));d=read('r5_fits_'+tic+'.csv')[0]
    p,e,tp=[float(d[k]) for k in ('P_d','e','Tperi_btjd')]
    oc,v=orbit(tic,m)(t)
    ph=TAU*(t-float(diag[tic]['p'])-oc/86400)/float(diag[tic]['period'])
    # broad, rounded extra scatter for blending, jitter and spectral modelling
    u=np.hypot(err,2 if tic==ids[0] else 5)
    X=np.column_stack([np.ones_like(t),np.sin(ph),np.cos(ph)])
    M=np.column_stack([X,v])
    rows=[]
    def record(label,X,y,v,u):
        N=np.column_stack([X,v])
        c,se,q,s=line(N,y,u)
        b,be,q0,s0=line(X,y,u)
        return dict(tic=tic,model=label,n=len(y),chi0=q0,chi1=q,rms0=s0,rms1=s,scale=c[-1],error=se[-1],K1=np.hypot(c[1],c[2]) if len(c)>2 else 0)
    for x,label in [(X[:,:1],'constant'),(X,'inner'),(np.column_stack([X,np.sin(ph*2),np.cos(ph*2)]),'harmonic')]:
        rows.append(record(label,x,y,v,u))
    bs=[]
    for ti in t:
        j=abs(t-ti)>1
        bs.append(line(M[j],y[j],u[j])[0][-1])
    print(tic,'delete 1d',min(bs),max(bs))
    for label,sel in [('early',t<1000),('late',t>=1000),('outside eclipses',abs(np.sin(ph))>.5)]:
        rows.append(record(label,X[sel],y[sel],v[sel],u[sel]))
    # Wrong phases of same shape, fixed inner phases and unconstrained velocity sign
    H=np.linalg.qr(X/u[:,None])[0]
    def proj(A):
        z=A/u
        return z-(z@H)@H.T
    z=proj(y)
    def score(V):
        b=proj(V)
        return (b@z)**2/(b*b).sum(-1)
    shifts=np.arange(10000)/10000
    power=score(orbit(tic,m)(t+p*shifts[:,None])[1])
    print('wrong phase',np.mean(power>=power[0]-1e-8),power[0],max(power),shifts[power.argmax()])
    for r in [r for r in read('r5_fits_'+tic+'.csv') if r['stage']=='joint'][:5]:
        pp=float(r['P_d']);vel=orbit(tic,m,r)(t)[1]
        rows.append(record('orbit '+str(round(pp,2)),X,y,vel,u))
    # Fit outer timing + velocities with signed scale free. Profile nuisance parameters.
    def calc(q,full=False):
        P,E,T=q
        ang=[m.span/P,E,(m.epoch-T)/P]
        cost,res,K,w,c=m.solve(ang,True)
        a=kepler(TAU*(t-T)/P,E)
        velocity=TAU/P*(c[-1]*np.cos(a)-c[-2]*np.sin(a))/(1-E*np.cos(a))*299792.458/86400
        B=np.column_stack([X,velocity])
        co=np.linalg.lstsq(B/u[:,None],y/u,rcond=None)[0]
        if full:
            f=(K/499.004784)**3/(P/365.25)**2
            print('timing refit',q,'K',K,'omega',np.rad2deg(w),'rv',co,'chi',cost,np.sum(((y-B@co)/u)**2),'f',f,'m3sin3 if C',f*(1-co[-1])**2)
        return np.r_[res*m.w,(y-B@co)/u]
    sol=least_squares(calc,[p,e,tp],bounds=([p*.9,0,tp-p/2],[p*1.1,.9,tp+p/2]),x_scale=[5,.05,30])
    calc(sol.x,True)
    # use a local quadratic estimate to propagate the TESS-only outer shape into predicted velocities
    def samples(q):return calc(q)[:len(m.t)]
    orig=[p,e,tp]
    L=least_squares(samples,orig,max_nfev=1).jac
    rng=np.random.default_rng(38)
    draws=rng.multivariate_normal(orig,np.linalg.inv(L.T@L),size=2000)
    val=[]
    for P,E,T in draws:
        if not .01<E<.90:continue
        vel=orbit(tic,m,dict(P_d=P,e=E,Tperi_btjd=T))(t)[1]
        val.append(line(np.column_stack([X,vel]),y,u)[0][-1])
    print('scale propagation (local)',np.percentile(val,[5,50,95]))
    return rows
if __name__=='__main__':
    save('r5_velocity.csv',[r for tic in ids for r in study(tic)])
