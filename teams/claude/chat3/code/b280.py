from po import *;import copy
s,b,x=run('280321964');rng=np.random.default_rng(5);c0=2*b.cost
print('best',c0,s.phys(b.x))
def prof(P):
    z=s.fit('tvp',[P],ntop=8,lock=True);return 2*z.cost,z.x
out=[]
for P in np.geomspace(5,60,34)*YR:
    c,q=prof(P);d=s.phys(q);out.append((P/YR,c-c0,d));print('%.1f yr dchi2 %.1f e %.2f i %.0f ap %.2f a3 %.2f size %.2f m3 %.2f mp %.2f'%(P/YR,c-c0,d['e'],d['i'],d['ap'],d['a3'],d['size'],d['m3'],d['mp']),flush=True)
R=[]
for k in range(120):
    z=copy.copy(s)
    for n,w in(('T','wt'),('V','wv'),('W','wp')):
        a=getattr(s,n);j=np.sort(rng.integers(0,len(a),len(a)));setattr(z,n,a[j]);setattr(z,w,getattr(s,w)[j])
        if n=='T':z.At=s.At[j]
        if n=='V':z.Av=s.Av[j]
        if n=='W':z.Ap=s.Ap[j];z.sn,z.cs=s.sn[j],s.cs[j]
    z.Q={}
    if np.linalg.matrix_rank(z.At)<3:continue
    for n,A,w,y in(('t',z.At,z.wt,z.T[:,1]),('v',z.Av,z.wv,z.V[:,1]),('p',z.Ap,z.wp,z.W[:,3])):
        q=np.linalg.qr(A*w[:,None])[0];yy=y*w;z.Q[n]=(q,yy-q@(q.T@yy))
    f=z.fit('tvp',np.geomspace(1500,15000,40),ntop=5,nf=40);R.append(z.phys(f.x))
    # velocity of the bright star at 2027.0
    P,e,E,_,_=s.orb(np.array([4407.]),f.x);d=1-e*np.cos(E);v=(-np.sin(E)/d*np.sin(f.x[3])+np.sqrt(1-e*e)*np.cos(E)/d*np.cos(f.x[3]))*2*np.pi/P*KM*z.a3
    z.resB(f.x,'tvp');P2,e2,E2,_,_=s.orb(z.V[:,0],f.x);d2=1-e2*np.cos(E2);cv=(-np.sin(E2)/d2*np.sin(f.x[3])+np.sqrt(1-e2*e2)*np.cos(E2)/d2*np.cos(f.x[3]))*2*np.pi/P2*KM*z.a3;g=np.sum((z.V[:,1]-cv)*z.wv**2)/np.sum(z.wv**2);R[-1]['v2027']=float(v[0]+g);R[-1]['gam']=float(g)
for k in R[0]:print(k,np.round(np.percentile([r[k] for r in R],[2.5,16,50,84,97.5]),2))
pickle.dump((out,R),open('b280.pkl','wb'))
