import pickle
exec(open('/home/claude/rv/we/weigh.py').read());import time
ST=json.load(open('/home/claude/rv/we/start.json'))
def centre(w):   # middle of a dip at half depth, None if the dip is not whole
    y=w['y']/np.percentile(w['y'],80);d=1-y;m=np.sort(d)[-3] if len(d)>20 else d.max()
    if m<max(4*np.median(abs(np.diff(y))),.004): return None
    i=np.where(d>m/2)[0]
    if i[0]==0 or i[-1]==len(d)-1: return None
    f=lambda a,b:w['t'][a]+(m/2-d[a])/(d[b]-d[a])*(w['t'][b]-w['t'][a]);a,b=f(i[0]-1,i[0]),f(i[-1]+1,i[-1]);return (a+b)/2,b-a,m
def run(tic,half=1.0,ld=(.3,.25),skip=(),J=.6,binm=10,rounds=3,fixsec=None,wide=2.5,show=True,start=None):
    s0=ST[tic];g=RR[tic]['gaia_dr4'];P,T=float(RR[tic]['lap_d']),float(RR[tic]['eclipse_btjd'])
    W0=tessecl(tic,P,T,[0],wide,30);c0=[(w['n'],*centre(w)) for w in W0 if centre(w)];ph=fixsec or s0['ph'];W1=tessecl(tic,P,T,[ph],wide,30);c1=[(w['n'],*centre(w)) for w in W1 if centre(w)]
    if len(c0)>1 and c0[-1][0]!=c0[0][0]: P,T=np.polyfit([c[0] for c in c0],[c[1] for c in c0],1)
    elif c0: T=c0[0][1]-c0[0][0]*P
    if c1: ph=np.median([(c[1]-T)/P-c[0] for c in c1]);
    if show: print(tic,'main',[(c[0],round(c[1],3),round(c[2],3),round(c[3],3)) for c in c0],'second',[(c[0],round(c[1],3),round(c[2],3),round(c[3],3)) for c in c1],'phase %.5f'%ph)
    D=data(tic);t,v,s=D['rv']
    def f(p):
        e=np.hypot(p[0],p[1])
        if e>.95: return np.full(len(t)+1,1e3)
        w=np.arctan2(p[1],p[0]);tp=T-tc(P,e,w,0.,s0['side']);q=((tc(P,e,w,tp,-s0['side'])-T)/P-ph+.5)%1-.5;return np.r_[(v-p[3]-p[2]*rvm(t,P,e,w,tp))/np.hypot(s,.5),q/(3e-4 if c1 else .05)]
    b=least_squares(f,[s0['e']*np.cos(np.radians(s0['w'])),s0['e']*np.sin(np.radians(s0['w'])),s0['K'],np.median(v)],loss='soft_l1',f_scale=3).x
    S=Star(tic,s0['side'],[0,ph],half=half,ld=ld,skip=skip,binm=binm,lap=P,T=T);d1=np.median([c[2] for c in c0]) if c0 else .4;rs=np.pi*d1/P*.9;best=None;W=S.W;nl=S.nl;S.W=[];S.nl=0
    for Om in np.arange(0,2*np.pi,.7):
        p=np.r_[P,b[0],b[1],T,b[2],rs/2,rs/2,.005,J,.5,Om,0.];z=least_squares(lambda q:S.res(np.r_[p[:7],q[0],p[8],q[1],q[2],0.]),[.02,.5,Om],x_scale=[.03,.1,.2],loss='soft_l1',f_scale=3,bounds=([0,0,-20],[.3,50,20]))
        if best is None or z.cost<best[0]: best=(z.cost,z.x)
    S.W=W;S.nl=nl;R=[]
    for q1,q2,jj in ([start] if start else [(.35,.65,J),(.65,.35,J),(.5,.5,J),(.25,.75,J*2),(.75,.25,J*2)]):   # different shares of the two sizes
        S.keep=None;S.jr=1.;S.ja=.05
        for w_ in S.W: w_.pop('s',None);w_['s']=.004
        p=np.r_[P,b[0],b[1],T,b[2],rs*q1,rs*q2,.003,jj,best[1][1],best[1][2],0.]
        try: r=S.fit(p,rounds=rounds)
        except Exception as x: print('   fit failed',repr(x)[:90]);continue
        a,bb,L=S.res(S.p,True);lc=[(w_['S'],w_['kind'],round(w_['s']*1e3,2),round(float(np.sqrt(np.mean((x*w_['s'])**2))*1e3),2)) for w_,x in zip(S.W,L)];rms=np.sqrt(np.mean(np.concatenate([(x*w_['s'])**2 for w_,x in zip(S.W,L)])));R.append((rms,S.p.copy(),S.C.copy(),S.q.copy(),S.jr,S.ja,S.keep.copy(),[w_['s'] for w_ in S.W],lc,derive(S,S.p,S.q)))
    R.sort(key=lambda x:x[0]);
    for x in R[:3]: print('   rms %.2f ppt'%(x[0]*1e3),{k:round(float(v),4) for k,v in x[9].items()},'l3',x[1][12:].round(3),'jr %.2f ja %.3f out %d'%(x[4],x[5],(~x[6]).sum()))
    x=R[0];S.p,S.C,S.q,S.jr,S.ja,S.keep=x[1],x[2],x[3],x[4],x[5],x[6]
    for w_,s_ in zip(S.W,x[7]): w_['s']=s_
    S.res(S.p,True);print('   per event (sector, kind, noise, rms ppt)',x[8]);S.all=R;return S
def bcg(T): x=T-5772.;return 6.0e-2+6.731e-5*x-6.647e-8*x**2+2.859e-11*x**3-7.197e-15*x**4   # Gaia G correction to all light, Andrae et al. 2018, 4,000 to 8,000 K
def pl(lam,T): return 1/(np.exp(1.4387769e7/lam/T)-1)
def cooler(J,T1,lam=787.):   # temperature of star 2 from the brightness ratio per area
    g=np.linspace(2500,12000,2000);return np.interp(J*pl(lam,T1),pl(lam,g),g)
def scan(S,ks):
    p0=S.p.copy();out=[];p=p0
    for part in(sorted([k for k in ks if k>=p0[6]/p0[5]]),sorted([k for k in ks if k<p0[6]/p0[5]],reverse=True)):
        p=p0.copy()
        for k in part:
            rs=p[5]+p[6];q0=p.copy();q0[5]=rs/(1+k);q0[6]=rs*k/(1+k);idx=[i for i in range(len(p)) if i!=6];xs=np.maximum(np.sqrt(np.abs(np.diag(S.C)))[idx],1e-7)
            def f(u): q=np.empty(len(p));q[idx]=u;q[6]=k*abs(u[5]);return S.res(q)
            r=least_squares(f,q0[idx],x_scale=xs,loss='soft_l1',f_scale=3,max_nfev=30,diff_step=1e-5);q=np.empty(len(p));q[idx]=r.x;q[6]=k*r.x[5];S.res(q);out.append((k,2*r.cost,derive(S,q,S.q),q));p=q
    return sorted(out,key=lambda x:x[0])
def orbiterr(S,n=200,seed=0):   # errors of swing a1 and light path a0 by drawing the visits again
    rng=np.random.default_rng(seed);p0=S.p.copy();D=S.D;rv,as_=D['rv'].copy(),D['as'].copy();W=S.W;nl=S.nl;kp=S.keep.copy();B=[];S.W=[];S.nl=0
    P,e,w,T=S.orbit(p0)
    for _ in range(n):
        i=rng.integers(0,rv.shape[1],rv.shape[1]);j=rng.choice(np.where(kp)[0],kp.sum());D['rv']=rv[:,i];D['as']=as_[:,j];S.keep=np.ones(len(j),bool)
        f=lambda u:np.r_[S.res(np.r_[p0[0],u[0],u[1],p0[3],u[2],p0[5:9],u[3],u[4],0.]),(u[0]-p0[1])/3e-3]
        r=least_squares(f,[p0[1],p0[2],p0[4],p0[9],p0[10]],x_scale=[.01,.01,.5,.02,.05],loss='soft_l1',f_scale=3,max_nfev=30);u=r.x;S.res(np.r_[p0[0],u[0],u[1],p0[3],u[2],p0[5:9],u[3],u[4],0.]);e=np.hypot(u[0],u[1]);B.append((u[2]*P*86400*np.sqrt(1-e*e)/2/np.pi/1.495978707e8,u[3]/S.q[2],S.q[2],e,u[2]))
    D['rv'],D['as'],S.W,S.nl,S.keep=rv,as_,W,nl,kp;S.res(p0);return np.array(B)
def combine(S,sc,B,n=40000,seed=1,eT=.02,eA=.05,show=True):
    x=SR[S.D['g']];rng=np.random.default_rng(seed);Tc,Ag=f_(x,'teff'),f_(x,'ag');G=f_(x,'phot_g_mean_mag');npt=sum(len(w['t']) for w in S.W)+len(S.D['rv'][0])+S.keep.sum();ks=np.array([s[0] for s in sc]);c=np.array([s[1] for s in sc]);sc_f=max(1,c.min()/npt);c=(c-c.min())/sc_f
    k=rng.uniform(ks[0],ks[-1],n);I=lambda nme:np.interp(k,ks,[s[2][nme] for s in sc]);ch=np.interp(k,ks,c);r1,r2,J=I('r1'),I('r2'),I('J');i=rng.integers(0,len(B),n);a1,a0,plx=B[i,0]/np.sin(np.radians(I('inc'))),B[i,1],B[i,2]
    T=Tc*(1+eT*rng.normal(size=n));A=np.maximum(0,Ag+eA*rng.normal(size=n)+.0*Ag);T1=T.copy()
    for _ in range(4): T2=cooler(J,T1);JG=pl(640.,T2)/pl(640.,T1);lG=JG*r2**2/(r1**2+JG*r2**2);T1=T+lG*(T1-T2)
    MG=G+5*np.log10(plx/100)-A;M1g=MG-2.5*np.log10(1-lG);L1=10**(-.4*(M1g+bcg(T1)-4.74));R1=np.sqrt(L1)*(5772/T1)**2;a=R1/r1*.00465047;P=S.p[0]/365.25;M=a**3/P**2;m2=M*a1/a;m1=M-m2;z=(a1-a0)-lG*a;sg=np.std(B[:,0]-B[:,1]);w=np.exp(-.5*ch-.5*(z/sg)**2)*(m1>0);wB=np.exp(-.5*ch)*(m1>0)
    aA=(a1-a0)/lG;MA=aA**3/P**2
    def q(v,w):
        o=np.argsort(v);cw=np.cumsum(w[o])/w.sum();return [float(np.interp(u,cw,v[o])) for u in(.16,.5,.84)]
    R=dict(m1=q(m1,w),m2=q(m2,w),R1=q(R1,w),R2=q(R1*r2/r1,w),T1=q(T1,w),T2=q(T2,w),lG=q(lG,w),k=q(k,w),a=q(a,w),m1_B=q(m1,wB),m2_B=q(m2,wB),MA=q(MA,wB),M_B=q(M,wB),a1=q(a1,w),a0=q(a0,w),miss=float(np.sum(wB*z)/wB.sum()/np.sqrt(sg**2+np.average((lG*a-np.average(lG*a,weights=wB))**2,weights=wB))),eff=float(w.sum()**2/(w**2).sum()))
    if show:
        print('   Gaia: T %.0f Ag %.2f logg %.2f [Fe/H] %.2f; swing a1 %.4f+-%.4f, light path a0 %.4f+-%.4f, difference %.4f+-%.4f AU'%(Tc,Ag,f_(x,'logg'),f_(x,'mh'),np.mean(B[:,0]),np.std(B[:,0]),np.mean(B[:,1]),np.std(B[:,1]),np.mean(B[:,0]-B[:,1]),sg))
        for a_,b_ in R.items(): print('     ',a_,b_ if np.isscalar(b_) else '%.3f (%.3f..%.3f)'%(b_[1],b_[0],b_[2]))
    return R

def full(tic,n=9,wd=.12,**kw):
    S=run(tic,**kw);k0=S.p[6]/S.p[5];ks=np.unique(np.r_[k0*(1+wd*np.linspace(-1,1,n))]);sc=scan(S,ks);print('   size ratio / chi2',[(round(s[0],3),round(s[1]),round(s[2]['lT'],3)) for s in sc]);B=orbiterr(S,150);R=combine(S,sc,B);pickle.dump(dict(tic=tic,p=S.p,C=S.C,sc=sc,B=B,R=R,N=S.N,l3=S.l3,out=int((~S.keep).sum()),jr=S.jr,ja=S.ja,W=[{k:w[k] for k in('S','kind','n','t','y','m','z','c','yy','s')} for w in S.W]),open(f'/home/claude/rv/we/res_{tic}.pkl','wb'));return S,R
# --- changed after seeing the first stars (written down in the report): speeds are light-weighted too, so the weight ratio comes from positions + eclipses
def weights(R0,g,n=60000,seed=1,eT=.02,eA=.05,show=True,Tc=None):
    x=SR[g];rng=np.random.default_rng(seed);Tc=Tc or f_(x,'teff');Ag=f_(x,'ag');Ag=0. if not np.isfinite(Ag) else Ag;G=f_(x,'phot_g_mean_mag');sc,B=R0['sc'],R0['B'];npt=sum(len(w['t']) for w in R0['W']);ks=np.array([s[0] for s in sc]);c=np.array([s[1] for s in sc]);c=(c-c.min())/max(1,c.min()/npt)
    k=rng.uniform(ks[0],ks[-1],n);I=lambda m:np.interp(k,ks,[s[2][m] for s in sc]);w=np.exp(-.5*np.interp(k,ks,c));r1,r2,J=I('r1'),I('r2'),I('J');i=rng.integers(0,len(B),n);si=np.sin(np.radians(I('inc')));a1,a0,plx=B[i,0]/si,B[i,1],B[i,2]
    T=Tc*(1+eT*rng.normal(size=n));A=np.maximum(0,Ag+eA*rng.normal(size=n));T1=T.copy()
    for _ in range(5): T2=cooler(J,T1);JG=pl(640.,T2)/pl(640.,T1);lG=JG*r2**2/(r1**2+JG*r2**2);T1=T+lG*(T1-T2)
    MG=G+5*np.log10(plx/100)-A;L1=10**(-.4*(MG-2.5*np.log10(1-lG)+bcg(T1)-4.74));R1=np.sqrt(L1)*(5772/T1)**2;a=R1/r1*.00465047;P=R0['p'][0]/365.25;M=a**3/P**2;q=a0/a+lG;m2=M*q;m1=M-m2;ok=(m1>0)&(m2>0);w=w*ok;K1=q*a*1.495978707e8*2*np.pi*si/(R0['p'][0]*86400)/np.sqrt(1-I('e')**2);beta=q-a1/a
    def u(v):
        o=np.argsort(v);cw=np.cumsum(w[o])/w.sum();return tuple(float(np.interp(z,cw,v[o])) for z in(.5,.16,.84))
    R=dict(M=u(M),m1=u(m1),m2=u(m2),R1=u(R1),R2=u(R1*r2/r1),T1=u(T1),T2=u(T2),lG=u(lG),lT=u(I('lT')),a=u(a),K1_true=u(K1),K1_seen=(float(np.mean(B[:,4])),float(np.mean(B[:,4])-np.std(B[:,4])),float(np.mean(B[:,4])+np.std(B[:,4]))),blend=u(beta),a1=u(a1),a0=u(a0),m2_speeds=u(M*a1/a),logg1=u(4.438+np.log10(np.maximum(m1,1e-3)/R1**2)),logg2=u(4.438+np.log10(np.maximum(m2,1e-3)/(R1*r2/r1)**2)),plx=u(plx))
    if show:
        for a_,b_ in R.items(): print('     %-10s %.3f (%.3f..%.3f)'%(a_,*b_))
    return R
