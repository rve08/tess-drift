"""Fair luck tests: real and invented orbits get the same sizes, the same sign rule and the same treatment of outliers."""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
from t4 import *
import t3
def orbits(n,seed):
    r=np.random.default_rng(seed)
    return [(np.exp(r.uniform(np.log(300),np.log(12000))),r.uniform(0,.8),r.uniform(0,tau),r.uniform(0,tau)) for _ in range(n)]
def fair(t,m,P,q,size,H,s,n=1000,nb=300,seed=11):
    """allowed waves: opposite to the speeds, 0.2 to 5 times their size, for every orbit. a: weights as in t4 (from the real orbit). b: every orbit finds its own outliers"""
    k=np.isfinite(m);t,m=t[k],m[k]-np.median(m[k]);x=t-t.mean();T=np.ptp(t);f=1/P+np.arange(-1.5,1.5001,.05)/T
    R=np.exp(np.linspace(np.log(.2),np.log(5),81));A=-R*size/86400;A=A[abs(A)<=.25*P]
    def resid(V,a,fb,w):
        ph=tau*fb*(x-a*V);X=np.c_[(np.ones(len(x)),)+tuple(g_(k_*ph) for k_ in range(1,H+1) for g_ in(np.cos,np.sin))];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];return m-X@c
    V=shape(t,*q)[1];w=np.ones(len(x))/s**2
    for _ in range(4):
        o,fb=scan(x,m,w,V,f,A,H);i=int(np.argmin(o));w=1/s**2/(1+(resid(V,A[i],fb[i],w)/s/3)**2)
    o,fb=scan(x,m,w,V,f,A,H);i=int(np.argmin(o));real=o[i];q0=scan(x,m,w,V,f,np.zeros(1),H)[0][0]
    rank=[scan(x,m,w,shape(t,*qq)[1],f,A,H)[0].min()<=real for qq in orbits(n,seed)]
    def own(V):
        w=np.ones(len(x))/s**2
        for _ in range(2):
            o,fb=scan(x,m,w,V,f,A,H);i=int(np.argmin(o));r=resid(V,A[i],fb[i],w);w=1/s**2/(1+(r/s/3)**2);r=resid(V,A[i],fb[i],w)
        return float(np.sum(9*np.log(1+(r/s/3)**2)))
    L0=own(V);rb=[own(shape(t,*qq)[1])<=L0 for qq in orbits(nb,seed+1)]
    return dict(fair=float(np.mean(rank)),own=float(np.mean(rb)),fgain=float((q0-real)/max(1,real/max(1,len(x)-2*H-3))),fratio=float(R[i]),fedge=bool(i in(0,len(A)-1)))
def fairtess(x,P,q,size,n=1000,seed=12):
    """one time per sector; same allowed waves for every orbit, five starting sizes to count the cycles"""
    t,y,e=x[:,0],x[:,1],np.hypot(x[:,2],10.);h=P*43200;T=np.ptp(t);G=np.linspace(-1,1,81)*h*2/T;B=np.c_[np.ones(len(t)),(t-t.mean())/1000]
    def one(V,free=False):
        best=(1e99,0)
        for r0 in (.3,.7,1.3,2.5,4.5):
            for s in G:
                mo=s*(t-t.mean())-r0*size*V;d=y-mo;d=(d-d[0]+h/2)%h-h/2+d[0]+mo;c=np.linalg.lstsq(np.c_[B,V]/e[:,None],d/e,rcond=None)[0];r=-c[2]/size
                if not .2<=r<=5:
                    r=min(max(r,.2),5);c=np.linalg.lstsq(B/e[:,None],(d+r*size*V)/e,rcond=None)[0];z=(d+r*size*V-B@c)/e
                else: z=(d-np.c_[B,V]@c)/e
                u=z@z
                if u<best[0]-1e-9: best=(u,r)
        return best
    b=one(shape(t,*q)[1]);return dict(tn=len(t),tseasons=int(1+np.sum(np.diff(np.sort(t))>120)),tfair=float(np.mean([one(shape(t,*qq)[1])[0]<=b[0] for qq in orbits(n,seed)])),tratio=float(b[1]),tmiss=float(np.sqrt(b[0]/len(t))))
def job(a):
    s,o,w3,x=a;P=M[s]['P_in'];q=(o['p'][0]*1000,*o['p'][1:4]);size=o['K']*o['P']*86400/tau/299792.458;r=dict(gaia_dr4=s)
    try:
        t,m=light(s)
        if 'H' not in w3: w3=clock4(t,m,P,q,size,n=1)
        r.update(H=w3['H'],old=w3.get('better'),gain=w3['gain'],ratio=w3['ratio'],edge=w3['edge']);r.update(fair(t,m,P,q,size,w3['H'],w3['sd']))
    except Exception as e: r['fail']=repr(e)[:200]
    try:
        if x is not None and len(x)>=3: r.update(fairtess(np.array(x),P,q,size))
    except Exception as e: r['tfail']=repr(e)[:200]
    return r
def wrong(a):
    """a star's light with the orbit of another star; the rankings are only made if gain, direction, size and edge pass"""
    s,o,_,_=a;P=M[s]['P_in'];q=(o['p'][0]*1000,*o['p'][1:4]);size=o['K']*o['P']*86400/tau/299792.458
    try:
        t,m=light(s);w=clock4(t,m,P,q,size,n=1);r=dict(gaia_dr4=s,gain=w['gain'],ratio=w['ratio'],edge=w['edge'])
        if w['gain']>=25 and .2<=w['ratio']<=5 and not w['edge']: r['old']=clock4(t,m,P,q,size)['better'];r.update(fair(t,m,P,q,size,w['H'],w['sd'],n=400,nb=100))
        return r
    except Exception as e: return dict(gaia_dr4=s,fail=repr(e)[:100])
def knownfair(tic):
    r=sl.BY[tic];S=Star(tic,clk=False);S.fit('SP');d=S.sizes(S.p,'SP');q=(S.p[0]*1000,*S.p[1:4]);z=np.load(sl.G+f"cache/slide/{r['gaia_dr4']}.npz")['a'];P=float(r['P_in']);size=d['K']*d['P']*86400/tau/299792.458;w=clock4(z[0],z[5],P,q,size,n=1)
    return tic,dict(gain=w['gain'],ratio=w['ratio'],edge=w['edge'],**fair(z[0],z[5],P,q,size,w['H'],w['sd']))
def bothways(a):
    """same sizes for all, wrong direction allowed for the invented orbits too (the strictest reading)"""
    s,o=a;P=M[s]['P_in'];q=(o['p'][0]*1000,*o['p'][1:4]);size=o['K']*o['P']*86400/tau/299792.458;t,m=light(s);return s,clock4(t,m,P,q,size,n=1000)['better']
