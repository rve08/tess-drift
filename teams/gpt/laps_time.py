from laps_light import *
from scipy.optimize import least_squares
# Seeds in days from observed dips. Separate initial rates just localize minima.
seeds={
ids[0]:[(1959.7065,2.717844,.055,.126,2.7),(1961.062,2.717844,.054,.041,2.7),
        (1957.71,14.9765,.10,.08,3.8),(1965.46,14.9675,.113,.014,3.6)],
ids[1]:[(1601.708,8.2186,.039,.020,2.),(1605.83,8.2186,.039,.020,2.),
        (1617.0041,11.167,.064,.14,2.3),(1622.534,11.167,.065,.115,2.3)],
ids[2]:[(1573.579,3.91813,.064,.022,2.4),(1575.503,3.91813,.064,.022,2.4),
        (1574.72,3.98861,.10,.078,5.),(1576.72,3.98861,.098,.012,5.)]}
def ephem(tic,s,j):
    ep,p,w,d,b=seeds[tic][j]
    if tic==ids[0] and j==3 and s in [50,51]:ep-=.065
    if tic==ids[1] and s>=38 and j>=2:
        d,w=(.044,.045) if j==2 else (.038,.045)
        if j==3:ep+=.016
    return ep,p,w,d,b
def events(key,t):
    tic,s,prod=key
    events=[]
    for j in range(4):
        ep,p,w,d,b=ephem(tic,s,j)
        for n in range(round((t.min()-ep)/p),round((t.max()-ep)/p)+1):
            tt=ep+n*p
            if t.min()-.2<tt<t.max()+.2:events.append((tt,j,n,w,d,b))
    return sorted(events)
def shape(x,k):return np.exp(-.69314718*abs(x)**k)
def run(key,raw=False,wide=False):
    tic,s,prod=key
    t,y,c=curve(key,raw)
    ev=events(key,t)
    sig=max(.0001,mad(np.diff(y))/np.sqrt(2))
    hits=[]
    for E in ev:
        tt,j,n,w,d,b=E
        pad=.12 if tic==ids[0] and j>=2 else .045
        tag=dict(tic=tic,sector=s,product=prod,pair='AB'[j//2],kind='ps'[j%2],cycle=n,seed=tt,cad=round(c*86400))
        others=[L for L in ev if L!=E and abs(L[0]-tt)<.24+2*L[3]+pad]
        close=min([abs(L[0]-tt) for L in others]+[9])
        side=.27+pad+(.06 if wide else 0)
        use=abs(t-tt)<side
        joint=[E]
        for L in others:
            if abs(L[0]-tt)<.18+pad and abs(L[0]-tt)<2*(w+L[3])+.04:joint.append(L)
            else: use&=abs(t-L[0])>1.82*L[3]+(.07 if tic==ids[0] and L[1]>=2 else .02)
        def record(reason,mid=np.nan,err=np.nan,depth=np.nan,width=np.nan,beta=np.nan,rms=np.nan):
            hits.append(dict(**tag,mid=mid,err=err,depth=depth,width=width,beta=beta,rms=rms,noise=sig,nearest=close,status=reason))
        x=t[use]-tt
        Y=y[use]-1
        if len(x)<max(12,4*len(joint)+5) or sum(abs(x)<w+pad)<3:record('gap');continue
        X=np.array([np.ones(len(x)),x,x*x]).T
        grid=x[:,None]+c*np.arange(-4,5)/9
        guess=[np.median(Y),0,0]
        lo=[-.25,-.6,-1.8]
        hi=[.25,.6,1.8]
        for u,k,_,W,H,B in joint:
            lim=.125 if tic==ids[0] and k>=2 else .048
            guess.extend([u-tt,W,H,B])
            lo.extend([u-tt-lim,.55*W,.05*H,1.35])
            hi.extend([u-tt+lim,1.5*W,1.85*H,9])
        def fun(z):
            pred=X@z[:3]
            for a,l,h,g in z[3:].reshape(-1,4):
                pred-=h*shape((grid-a)/l,g).mean(axis=1)
            return pred-Y
        fit=least_squares(fun,guess,bounds=(lo,hi),x_scale='jac',max_nfev=100)
        if not fit.success:record('nonconvergence');continue
        opt=least_squares(fun,fit.x,bounds=(lo,hi),x_scale='jac',loss='soft_l1',f_scale=2*sig,max_nfev=100)
        a,l,h,g=opt.x[3:7]
        z=(x-a)/l
        cov=np.linalg.pinv(opt.jac.T@opt.jac)
        rms=mad(opt.fun)
        infl=(opt.jac@cov[:,3])*opt.fun
        block=np.floor(x/max(c*1.1,.023)).astype(int)
        score=np.bincount(block-block.min(),weights=infl)
        err=86400*max(np.linalg.norm(score),np.sqrt(cov[3,3])*max(sig,rms))
        reason='ok'
        if not opt.success:reason='nonconvergence'
        elif min(sum((z*q>.4)&(z*q<1.46)) for q in (-1,1))<max(1,.35*l/c):reason='incomplete'
        elif min(a-lo[3],hi[3]-a)<.001 or l<lo[4]+.0001 or l>hi[4]-.0001:reason='bound'
        elif h<.42*d or h<5*np.sqrt(cov[5,5])*max(sig,rms) or err>l*86400*.22:reason='weak'
        elif close<.12:reason='unresolved overlap'
        elif rms>3*sig:reason='bad residual'
        record(reason,tt+a,err,h,l,g,rms)
    return hits
if __name__=='__main__':
    failed=[]
    for mode in ('main','alt','wide'):
        out=[]
        for tic in ids:
            for k in pick(tic,mode=='alt'):
                v=run(k,raw=mode=='alt' and k[-1]!='qlp',wide=mode=='wide')
                out.extend(v)
                if mode=='main':
                    print(k[0],k[1],*[sum(r['status']=='ok' and r['pair']+r['kind']==u for r in v) for u in ['Ap','As','Bp','Bs']],flush=True)
                    for r in v:
                        if r['status']!='ok':failed.append(r)
        save('laps_'+mode+'.csv',out)
    save('laps_cuts.csv',failed)
