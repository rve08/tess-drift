# TIC 298264838: does one shared orbit explain both clocks, with opposite signs? Control: same data with B's clock scrambled by moving whole observing runs, and A against B with the sign allowed to be free.
import numpy as np,sys,json
z=np.load('data/quad2_298264838.npz');tA,oA,eA,tB,oB,eB=z['tA'],z['oA'],z['eA'],z['tB'],z['oB'],z['eB']
def run(t):return np.cumsum(np.r_[0,np.diff(t)>40])
# throw out eclipses that disagree with their neighbours (gaps, scattered light)
g=np.ones(len(tA),bool)
for k in np.unique(run(tA)):
    i=np.where(run(tA)==k)[0]
    for j in i:
        n=i[(np.abs(tA[i]-tA[j])<15)&(i!=j)]
        if len(n)>1 and abs(oA[j]-np.median(oA[n]))>120:g[j]=False
print('eclipses thrown out',(~g).sum(),[(round(a),round(b)) for a,b in zip(tA[~g],oA[~g])]);tA,oA,eA=tA[g],oA[g],eA[g]
def jit(t,o,e):
    d=[(o[i+1]-o[i])**2/2-(e[i]**2+e[i+1]**2)/2 for i in range(len(t)-1) if t[i+1]-t[i]<6];return np.sqrt(max(np.median(d)*2.2,0))
jA,jB=jit(tA,oA,eA),jit(tB,oB,eB);print('extra scatter A %.0f s, B %.0f s'%(jA,jB));sA=np.sqrt(eA**2+max(jA,8)**2);sB=np.sqrt(eB**2+max(jB,12)**2)
def kep(M,e):
    E=M+e*np.sin(M)
    for _ in range(30):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def basis(t,P,e,M0):E=kep(2*np.pi*(t-2700)/P-M0,e);return np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e
def proj(t,s):   # remove constant + slope
    X=np.c_[np.ones(len(t)),(t-2700)/1000]/s[:,None];q,_=np.linalg.qr(X);return lambda y:y/s-q@(q.T@(y/s))
def fit(tA,oA,sA,tB,oB,sB,Ps,es=(0,.2,.4,.6,.75),nM=24,qs=np.r_[np.linspace(.3,3,16)]):
    pA,pB=proj(tA,sA),proj(tB,sB);a,b=pA(oA),pB(oB);c0=a@a+b@b;best=[]
    for P in Ps:
        m=(1e9,)
        for e in es:
            for M0 in np.arange(nM)/nM*2*np.pi if e>0 else [0.]:
                A=[pA(x) for x in basis(tA,P,e,M0)];B=[pB(x) for x in basis(tB,P,e,M0)]
                AA=np.array([[x@y for y in A] for x in A]);BB=np.array([[x@y for y in B] for x in B]);Aa=np.array([x@a for x in A]);Bb=np.array([x@b for x in B])
                for q in qs:
                    N=AA+q*q*BB;r=Aa-q*Bb;s=np.linalg.solve(N+np.eye(2)*1e-9,r);x=c0-r@s
                    if x<m[0]:m=(x,P,e,M0,q,*s)
        best.append(m)
    return c0,best
if __name__=='__main__':
    Ps=np.exp(np.arange(np.log(60),np.log(1500),.02));c0,b=fit(tA,oA,sA,tB,oB,sB,Ps);b.sort(key=lambda r:r[0]);print('no orbit chi2 %.0f for %d points'%(c0,len(tA)+len(tB)-4));sh=[]
    for r in b:
        if all(abs(np.log(r[1]/x))>.06 for x in sh):sh.append(r[1]);print('  P_out %.0f d  e %.2f  chi2 %.0f  M_A/M_B %.2f  size on A %.0f s'%(r[1],r[2],r[0],r[4],np.hypot(*r[5:])))
        if len(sh)==6:break
    # same sign instead of opposite sign (both clocks moved by something shared, e.g. the spacecraft clock or a common wobble)
    c1,bs=fit(tA,oA,sA,tB,-oB,sB,Ps);print('same-sign model best chi2 %.0f at P %.0f'%(min(bs)[0],min(bs)[1]))
    rng=np.random.default_rng(1);R=run(tB);RA=run(tA);G=[]
    Pc=np.exp(np.arange(np.log(60),np.log(1500),.05))
    c_,br=fit(tA,oA,sA,tB,oB,sB,Pc,es=(0,.4,.7),nM=12,qs=np.linspace(.4,2.5,6));real=c_-min(br)[0]
    for k in range(int(sys.argv[1]) if len(sys.argv)>1 else 60):
        o=oB.copy()          # each run of B gets a random sign and is read backwards or forwards: keeps the wiggles inside runs, breaks the link with A
        for u in np.unique(R):
            i=np.where(R==u)[0];v=o[i]*(1 if rng.random()<.5 else -1);o[i]=v[::-1] if rng.random()<.5 else v
        c_,bb=fit(tA,oA,sA,tB,o,sB,Pc,es=(0,.4,.7),nM=12,qs=np.linspace(.4,2.5,6));G.append(c_-min(bb)[0])
    G=np.array(G);print('gain of the shared orbit: real %.0f; scrambled median %.0f, 95%% %.0f, max %.0f; as good or better %d of %d'%(real,np.median(G),np.percentile(G,95),G.max(),(G>=real).sum(),len(G)))
