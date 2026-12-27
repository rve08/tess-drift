"""lap and line-up dates from everything together: Gaia's orbit with its error table, the pair's clock, and the seen dips"""
from clock import *
from dates import draws,conj
def joint(t,Q,ev,n=60000,floor=0.,wander=.5,seed=3,share=None):
    """ev: list of (BTJD, kind or None). wander: how far a dip can lie from the line-up of the centres, days"""
    r=GR[U[t]['id']];P,e,w,T,wd,ed,Pd,Td,src=draws(r,n,seed);W=np.zeros(n);S=np.full(n,np.nan);keep=[]
    for i in range(n):
        c=conj(Pd[i],ed[i],wd[i],Td[i]);x=0
        for a,k in ev:
            z=[]
            for q in(0,1) if k is None else (k,):
                d=a-(c[q]+Z0B);z.append(abs(d-round(d/Pd[i])*Pd[i]))
            x+=(min(z)/wander)**2
        W[i]=x
    W=np.exp(-.5*(W-W.min()));i=np.random.default_rng(1).choice(n,4000,p=W/W.sum());ess=W.sum()**2/(W**2).sum()
    if Q is not None:
        t_,d,er=Q['t'],Q['d'],np.hypot(Q['e'],floor);X=[];SS=[]
        ap=float(r['semi_major_axis'])/float(r['parallax'])*499.005 if r['solution_type'].startswith('Orbital') else float(r['semi_amplitude_primary'])*P*86400/2/np.pi*np.sqrt(1-e*e)/299792.458
        for j in i:
            M=np.column_stack([np.ones(len(t_)),t_-t_.mean(),ap*kep(t_,Pd[j],ed[j],wd[j],Td[j]+Z0B)]);c=np.linalg.lstsq(M/er[:,None],d/er,rcond=None)[0];X.append(np.sum(((d-M@c)/er)**2));SS.append(c[2])
        X=np.array(X);SS=np.array(SS);X=X/max(1,X.min()/(len(t_)-4));V=np.exp(-.5*(X-X.min()));j=np.random.default_rng(2).choice(len(i),4000,p=V/V.sum());print('   chi2 min %.1f n %d, effective draws %.0f / %.0f'%(X.min(),len(t_),ess,V.sum()**2/(V**2).sum()),'share %.2f +- %.2f'%(SS[j].mean(),SS[j].std()));i=i[j]
    else: print('   effective draws %.0f'%ess)
    C=np.array([conj(Pd[k],ed[k],wd[k],Td[k]) for k in i])+Z0B
    print(t,'lap %.3f +- %.3f, e %.3f +- %.3f, w %.0f +- %.0f'%(Pd[i].mean(),Pd[i].std(),ed[i].mean(),ed[i].std(),np.degrees(wd[i]).mean(),np.degrees(wd[i]).std()));O=[]
    for k in(0,1):
        a=C[:,k]
        for m in range(int((1300-a.mean())/P),int((4780-a.mean())/P)+2):
            z=a+m*Pd[i];O.append((np.median(z),1.4826*np.median(abs(z-np.median(z))),k))
    return Pd[i],ed[i],wd[i],Td[i],sorted(O)
def day(b):
    import datetime;return (datetime.datetime(2000,1,1,12)+datetime.timedelta(days=b+2457000-2451545)).strftime('%d %b %Y %H:%M')
