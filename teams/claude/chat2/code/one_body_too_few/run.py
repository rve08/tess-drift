"""the three stories for every pair"""
from ground import *
from concurrent.futures import ProcessPoolExecutor
LAPS=np.exp(np.linspace(np.log(150),np.log(20000),160))
LAPC=np.exp(np.linspace(np.log(150),np.log(20000),54));LAPQ=set(LAPC[::4])
arr=lambda L:tuple(np.array([l[i] for l in L],float) for i in range(4))
def seasons(t): t=np.sort(t);return int(1+np.sum(np.diff(t)>100))
def wave(t,y,e,ec,k,Z,scale):
    """best second round wave: scan with Gaia's orbit free inside its errors (linearized), then full fits at the best laps"""
    m,A,_=gaia(k);X=Z['X'];q=Z['q'];s0=Z['c'][-1];dq=[]
    for j in range(7):
        d=np.zeros(7);d[j]=.02;dq.append(s0*(delay(t,m+A@(q+d))-delay(t,m+A@(q-d)))/.04)
    M=np.c_[X,np.array(dq).T]/(e*scale)[:,None];nx=X.shape[1];M=np.r_[M,np.c_[np.zeros((7,nx)),np.eye(7)]];Y=np.r_[(y-X@Z['c'])/(e*scale),-q]
    Q,_=np.linalg.qr(M);Y=Y-Q@(Q.T@Y);b0=Y@Y;o=[]
    for L in LAPS:
        if L>.7*Z.get('lapG',1e9)*1 and False: continue
        W=np.c_[np.sin(tau*t/L),np.cos(tau*t/L)]/(e*scale)[:,None];W=np.r_[W,np.zeros((7,2))];W=W-Q@(Q.T@W);c,*_=np.linalg.lstsq(W,Y,rcond=1e-8);o.append(b0-np.sum((Y-W@c)**2))
    return np.array(o),b0
def stories(L,k,full=True):
    t,y,e,ec=arr(L);ec=ec.astype(int);n=len(t);rng=np.random.default_rng(5);Q0=[np.zeros(7)]+[rng.normal(0,1.,7) for _ in range(7)]
    mn=lambda kd,qs:min((solve(t,y,e,ec,k,kd,q0=q_) for q_ in qs),key=lambda z:z['chi'])
    Z1=mn('1',Q0);Z2=mn('2',Q0[:4]+[Z1['q']]);sc=1.
    # second wave: full fit at every lap of a coarse list, then finer around the three best
    C=[]
    for L_ in LAPC:
        z=min((solve(t,y,e,ec,k,'3',q0=q_,lapw=L_) for q_ in(Z1['q'],Z2['q'])),key=lambda z:z['chi']) if L_ in LAPQ else solve(t,y,e,ec,k,'3',q0=Z1['q'],lapw=L_);z['lap']=L_;C.append(z)
    C.sort(key=lambda z:z['chi']);best=C[0]
    for z0 in C[:3]:
        st=1.045
        for _ in range(6):
            for L_ in(z0['lap']/st,z0['lap']*st):
                if 150<=L_<=20000:
                    z=solve(t,y,e,ec,k,'3',q0=z0['q'],lapw=L_);z['lap']=L_
                    if z['chi']<z0['chi']: z0=z
            st=1+(st-1)/2
        if z0['chi']<best['chi']: best=z0
    Z3=best
    for q_ in(Z3['q'],Z2['q']):
        z=solve(t,y,e,ec,k,'1',q0=q_)
        if z['chi']<Z1['chi']: Z1=z
    for q_ in(Z3['q'],Z1['q']):
        z=solve(t,y,e,ec,k,'2',q0=q_)
        if z['chi']<Z2['chi']: Z2=z
    dof=lambda Z,x=0:max(1,n-Z['nk']-x);red=[Z1['chi']/dof(Z1),Z2['chi']/dof(Z2),Z3['chi']/dof(Z3,1)];sc2=max(1.,min(red))
    bic=[Z1['chi']/sc2+Z1['nk']*np.log(n),Z2['chi']/sc2+Z2['nk']*np.log(n),Z3['chi']/sc2+(Z3['nk']+1)*np.log(n)]
    j=int(np.argmin(bic)) if n>=max(Z1['nk'],Z2['nk'])+4 else 0;Z=[Z1,Z2,Z3][j]
    return dict(n=n,bic=[float(b) for b in bic],best=j+1,sc=float(np.sqrt(sc2)),s=float(Z['c'][-1]),es=s_err(t,y,e,ec,k,Z,np.sqrt(sc2)),s1=float(Z1['c'][-1]),es1=s_err(t,y,e,ec,k,Z1,np.sqrt(max(1,red[0]))),chi=[float(z['chi']) for z in(Z1,Z2,Z3)],nk=[z['nk'] for z in(Z1,Z2,Z3)],pen=[z['pen'] for z in(Z1,Z2,Z3)],lap2=float(Z3['lap']),amp2=float(np.hypot(*Z3['c'][-3:-1])),bend=float(Z2['c'][-2]),Z=(Z1,Z2,Z3))
O=json.load(open(D+'times.json'))
def times(k):
    P,L=tess(k,O)
    if len(L)<4: return P,L
    r=O[k];y0=next(x for x in r['rows'] if f"{x['sector']}{x['src']}"==r['ref'])['e1']['oc'];G=[]
    for it in range(3):
        a=arr(L+G);t,y,e,ec=a;ec=ec.astype(int);rng=np.random.default_rng(5);Z=min((solve(t,y,e,ec,k,'1',q0=q_) for q_ in [np.zeros(7)]+[rng.normal(0,1.,7) for _ in range(5)]),key=lambda z:z['chi']);m,A,_=gaia(k);p=m+A@Z['q'];tm=t.mean();c=Z['c']
        model=lambda u:c[0]+c[1]*(np.asarray(u)-tm)/1000+c[-1]*delay(u,p)
        G=pieces(k,P,y0,model,O)
    return P,L+G
def one(k):
    try:
        P,L=times(k);nT=len({l[4] for l in L if l[4][0]=='T'})
        if len(L)<4: return k,dict(fail='few times')
        r=stories(L,k);r.pop('Z');r.update(P=P,L=L,sect=nT,seas=seasons(np.array([l[0] for l in L if l[4][0]=='T'])),tel=''.join(sorted({l[4][0] for l in L})),K=S[k]['K'],lap3=S[k]['lap3'],w2=W2.get(k,0.));return k,r
    except Exception as e:
        import traceback;return k,dict(fail=repr(e)[:100]+traceback.format_exc()[-300:])
if __name__=='__main__':
    K=sys.argv[2:] or [k for k in S if k in O];R={}
    with ProcessPoolExecutor(2) as ex:
        for k,r in ex.map(one,K): R[k]=r
    json.dump(R,open(D+sys.argv[1],'w'));print(len(R),sum('fail' in r for r in R.values()))
