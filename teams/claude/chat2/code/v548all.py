import sys;sys.path.insert(0,'/home/claude/rv/et');sys.argv=['x'];src=open('v548vim.py').read().split("if __name__")[0];exec(src);import time
ST=499.004784
def model(p,Fv=None,parts=False):
    P,e_,tp,w3,Om,ci,plx,M,mu,f3=p;Fv=F if Fv is None else Fv
    if not(500<P<9000 and 0<=e_<.95 and -1<ci<1 and plx>.3 and .5<M<60 and .05<mu<.9 and 0<f3<.9): return None
    aAU=(M*(P/365.25)**2)**(1/3);si=np.sqrt(1-ci*ci)
    x,q=geo(tc,P,e_,tp);v=x*np.sin(w3)+q*np.cos(w3);zz=aAU*si*v*ST;n=len(tc);X0=np.c_[np.ones(n),(tc-2700)/1000]
    r=[]
    for y,er,m in((e,ee,-mu*zz),(pd,pe,(1-mu)*zz)): A=X0/er[:,None];b=(y-m)/er;k=np.linalg.lstsq(A,b,rcond=None)[0];r.append(b-A@k)
    x,q=geo(t,P,e_,tp);u=x*np.cos(w3)-q*np.sin(w3);v=x*np.sin(w3)+q*np.cos(w3);g=(f3/Fv-mu)*aAU*plx;N=u*np.cos(Om)-v*np.sin(Om)*ci;Ea=u*np.sin(Om)+v*np.cos(Om)*ci
    y=(w-plx*pf-g*(N*c+Ea*s))/sig;A=np.c_[s,c,yr*s,yr*c]/sig[:,None];k=np.linalg.lstsq(A,y,rcond=None)[0];r.append(y-A@k)
    return r
def fun(p,Fv=None): r=model(p,Fv);return np.full(len(tc)*2+len(t),30.) if r is None else np.concatenate(r)
sc=np.array([40,.05,60,.2,.2,.05,.05,.5,.01,.02]);lo=[600,0,-1e5,-20,-20,-.999,.4,.6,.06,.01];hi=[8500,.94,1e5,20,20,.999,5,50,.85,.85]
def fit(x0,Fv=None,n=200): return least_squares(lambda p:fun(p,Fv),x0,x_scale=sc,bounds=(lo,hi),max_nfev=n)
if __name__=='__main__':
    global_best=[]
    for P in(1850,2000,2150):
        for w3 in(np.radians(26),np.radians(206)):
            for Om in np.arange(0,2*np.pi,np.pi/3):
                for ci in(.7,-.7):
                    try:r=fit([P,.42,204+P,w3,Om,ci,1.69,6.4,.339,.21],n=80)
                    except Exception: continue
                    global_best.append((2*r.cost,*r.x))
    global_best.sort();print('best solutions');seen=[]
    for g in global_best:
        k=(round(np.degrees(np.arccos(g[6]))/5),round((np.degrees(g[5])%360)/10))
        if k not in seen: seen.append(k);print('  chi2 %.1f P %.0f e %.2f w3 %.0f node %.0f tilt %.1f plx %.3f M %.2f mu %.3f f3 %.3f'%(g[0],g[1],g[2],np.degrees(g[4])%360,np.degrees(g[5])%360,np.degrees(np.arccos(g[6])),*g[7:11]))
        if len(seen)>5: break
    b=np.array(global_best[0][1:]);r=model(b);print('chi2 eclipses %.1f/11 pulses %.1f/11 positions %.1f/%d rms %.3f mas'%((r[0]**2).sum(),(r[1]**2).sum(),(r[2]**2).sum(),len(t),np.std(r[2]*sig)))
    # errors: positions weighted by their real scatter (0.05 mas), Metropolis
    sig2=max(.05,np.std(r[2]*sig)*1.1);sig=np.hypot(pe_*0,sig2)*np.ones(len(t));R=fit(b);b=R.x;print('refit with %.3f mas errors: chi2 %.1f'%(sig2,2*R.cost));J=R.jac*sc;Cv=np.linalg.inv(J.T@J)*np.outer(sc,sc);Lc=np.linalg.cholesky(Cv+1e-14*np.eye(10));rng=np.random.default_rng(0);p=b.copy();cc=2*R.cost;ch=[];acc=0
    for n in range(60000):
        q=p+Lc@rng.normal(size=10)*.7*(1 if rng.random()<.9 else 3);m=model(q)
        if m is not None:
            d=sum((x**2).sum() for x in m)
            if np.log(rng.random())<(cc-d)/2: p,cc=q,d;acc+=1
        ch.append(np.r_[cc,p])
        if n in(3000,8000,15000): Lc=np.linalg.cholesky(np.cov(np.array(ch[n//2:])[:,1:].T)+1e-12*np.eye(10))
    ch=np.array(ch[20000:]);print('accept %.2f'%(acc/60000));np.save('v548_chain.npy',ch);g=ch[:,1:]
    m3=g[:,7]*g[:,8];mp=g[:,7]*(1-g[:,8]);inc=np.degrees(np.arccos(g[:,5]))
    for nme,v in(('P (d)',g[:,0]),('P (yr)',g[:,0]/365.25),('e',g[:,1]),('closest (BTJD)',g[:,2]),('w third star',np.degrees(g[:,3])%360),('node',np.degrees(g[:,4])%360),('tilt',inc),('parallax',g[:,6]),('total mass',g[:,7]),('third star',m3),('pair',mp),('pair/third',mp/m3),('light share third',g[:,9]),('distance pc',1000/g[:,6]),('a AU',(g[:,7]*(g[:,0]/365.25)**2)**(1/3)),('least mutual tilt (inner 84.5)',np.minimum(abs(inc-84.5),abs(180-inc-84.5)))): q=np.percentile(v,[2.5,16,50,84,97.5]);print('%-32s %9.3f  68%% %.3f .. %.3f   95%% %.3f .. %.3f'%(nme,q[2],q[1],q[3],q[0],q[4]))
    # control: brightness values shuffled among the visits (eclipsed ones among themselves; then all)
    sig=np.hypot(pe_,.12);res=[]
    ie=np.where(F<.95)[0]
    for k in range(60):
        Fv=F.copy();Fv[ie]=F[rng.permutation(ie)];res.append(min(2*fit(x,Fv,40).cost for x in(b,np.r_[b[:4],b[4]+np.pi,b[5:]])))
    print('control, eclipse brightness shuffled among eclipsed visits: chi2 lowest %.0f median %.0f, real %.0f'%(min(res),np.median(res),(fun(b)**2).sum()))
