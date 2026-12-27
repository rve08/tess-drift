import requests; from two import *; from scipy.optimize import least_squares
for c in ('J/ApJS/259/66','J/MNRAS/527/3995','J/A+A/664/A96','J/A+A/682/A164','J/A+A/630/A128','J/ApJS/235/6'):
    try:
        x=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':c,'-out.max':1},timeout=60).text; print(c,'|',next((l[7:].strip() for l in x.split('\n') if l.startswith('#Title')),'NOT AT THIS MIRROR')[:110],'| rows',sum(1 for l in x.split('\n') if l and l[0]!='#')-3)
    except Exception as e: print(c,'failed',str(e)[:60])
# (a) which light does the second pair's dip come from? model: dip in seconds light = D/F1(t)^k ; k=1 unaffected by pair 1's eclipses, k=0 dip shares the dimming (would happen if it came from the star being eclipsed)
P1,T1=np.load('p1_350622185.npy');P2,T2=np.load('p2_350622185.npy');D=load('350622185');R=clean(D,P1,T1,P2,T2,w=3.,half2=.07); tt=np.concatenate([v[0] for v in D.values()]);yy=np.concatenate([v[1] for v in D.values()]);m1=binmed(((tt-T1)/P1)%1,yy,400);m1/=np.quantile(m1,.98)
Z=[]
for s,(t,r,sg) in R.items():
    x=(((t-T2)/P2+.5)%1-.5)*P2; n=np.round((t-T2)/P2).astype(int)
    for k in np.unique(n):
        q=(n==k)&(np.abs(x)<.13)
        if q.sum()<120 or (np.abs(x[q])<.02).sum()<20: continue
        xx=x[q]; sh=np.clip(1-np.abs(xx)/.0375,0,None); sh=np.where(sh>.75,.75,sh)/.75; F1=curve(((t[q]-T1)/P1)%1,m1); A=np.c_[np.ones(q.sum()),xx,-sh]; c=np.linalg.inv(A.T@A); b=c@A.T@r[q]; res=(r[q]-A@b).std(); w=sh.sum(); Z.append(((F1*sh).sum()/w,b[2],res*np.sqrt(c[2,2])))
Z=np.array(Z); e=np.hypot(Z[:,2],3e-4); f=lambda p:(p[0]*Z[:,0]**-p[1]-Z[:,1])/e; g=lambda I:least_squares(lambda p:((p[0]*Z[I,0]**-p[1]-Z[I,1])/e[I]),[.005,1]).x; rng=np.random.default_rng(1); b=np.array([g(rng.integers(0,len(Z),len(Z))) for _ in range(500)]); x=g(np.arange(len(Z))); print('(a) %d dips, brightness of pair 1 during dip %.2f to %.2f; exponent k=%.2f +- %.2f (1 = separate light, 0 = same star)'%(len(Z),Z[:,0].min(),Z[:,0].max(),x[1],b[:,1].std()))
# timing of pair 2 per year
for nm,lo,hi in (('2018-19',1,13),('2023',61,68),('2025',87,96)):
    X=np.concatenate([(((R[s][0]-T2)/P2+.5)%1-.5)*P2 for s in R if lo<=s<=hi]);Y=np.concatenate([R[s][1] for s in R if lo<=s<=hi]);q=np.abs(X)<.13;X,Y=X[q],Y[q]
    def c2(d): sh=np.clip(1-np.abs(X-d)/.0375,0,None);A=np.c_[np.ones(len(X)),X,-sh];b,rs,*_=np.linalg.lstsq(A,Y,rcond=None);return rs[0]
    G=np.linspace(-.006,.006,49);C=np.array([c2(d) for d in G]);p=np.polyfit(G,C,2);d=-p[1]/2/p[0];s2=C.min()/len(X);print('  pair 2 clock %s: %.0f +- %.0f s'%(nm,d*86400,86400*np.sqrt(s2/p[0])))
# (b) same test for the contact wave, one value per sector and per eclipse
P1,T1,Pc=np.load('b_par.npy'); D=load('298264838'); E=[]
for s,(t,y) in D.items():
    y=y/trend(t,y,6.); a=((t-T1)/P1)%1;c=((t-T1)/Pc)%1;m=np.ones(200);mc=np.ones(60)
    for _ in range(10): m=binmed(a,y/curve(c,mc),200);m/=np.median(m);mc=binmed(c,y/curve(a,m),60);mc/=mc.mean()
    F=curve(a,m);w=y/F-1;M=curve(c,mc)-1;n=np.round((t-T1)/P1).astype(int);x=(a+.5)%1-.5
    for k in np.unique(n):
        q=(n==k)&(np.abs(x)<.012)
        if q.sum()<25: continue
        l=(n==k)&(np.abs(x)<.2)&(np.abs(x)>.04); A=np.c_[M[q],np.ones(q.sum())]; b=(w[q]*M[q]).sum()/(M[q]**2).sum(); E.append((F[q].mean(),(w[q]*M[q]).sum(),(M[q]**2).sum()))
E=np.array(E);r=lambda I:E[I,1].sum()/E[I,2].sum();rng=np.random.default_rng(2);B=[r(rng.integers(0,len(E),len(E))) for _ in range(2000)];print('(b) %d eclipses, contact wave during main eclipse %.3f +- %.3f of normal, expected %.3f if separate light, below 1 if it were eclipsed too'%(len(E),r(np.arange(len(E))),np.std(B),1/E[:,0].mean()))
