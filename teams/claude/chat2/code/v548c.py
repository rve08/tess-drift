import sys,json;sys.path.insert(0,'/home/claude/rv/et');from v548 import *
col=sys.argv[1] if len(sys.argv)>1 else 'SAP_FLUX';tag=sys.argv[2] if len(sys.argv)>2 else 'SPOC'
z=np.load('v548_SAP_FLUX.npz');Fb=z['F'];D=dict(zip(z['S'],z['D']/86400));L=[l for l in load(col,tag) if l[0] in D]
# phase of the main eclipse: deepest point of the average pair curve
O={};g=np.linspace(0,P0,4000,endpoint=False)
for s,t,y in L: O[s]=solve(t,y,Fb)
nb=O[L[0][0]]['qb'];M=np.mean([np.interp((g+D[s])%P0,g,binb(g)@O[s]['qb'],period=P0) for s in O],0);T0=g[M.argmin()];print('main eclipse at',T0,'depth',M.max()-M.min())
C2=0;Rw=[];per=[]
def ring(P,sel=None,mode='time'):
    # add -dPulse/dt * cos,sin(orbital phase): one common number for all sectors and rhythms
    N=np.zeros((2,2));b=np.zeros(2);n=0;s2=0;each=[]
    for s,t,y in L:
        o=O[s];k=o['k'];w=2*np.pi*Fb;a=o['qp'];dp=np.zeros(len(t));idx=range(len(Fb)) if sel is None else sel
        for j in idx: x=w[j]*(t-2800.);dp+=w[j]*(-a[2*j]*np.sin(x)+a[2*j+1]*np.cos(x))
        ph=2*np.pi*(t-T0-D[s])/P;R=np.c_[-dp*np.cos(ph),-dp*np.sin(ph)]
        X=o['X'][k]
        if s not in Qs: Qs[s]=np.linalg.qr(X)[0]
        Q=Qs[s];R=R[k];R=R-Q@(Q.T@R);r=o['r'][k];r=r-Q@(Q.T@r);N+=R.T@R;b+=R.T@r;q=np.linalg.solve(R.T@R,R.T@r);each.append(q*86400);s2+=(r**2).sum();n+=len(r)
    q=np.linalg.solve(N,b)*86400;each=np.array(each);return q,np.sqrt(np.diag(np.linalg.inv(N))*s2/n)*86400,each
Qs={}
q,e,each=ring(P0);print('ring at 1.8052 d: cos %.2f s, sin %.2f s, white error %.2f %.2f; scatter between sectors gives error %.2f %.2f'%(*q,*e,*(each.std(0,ddof=1)/np.sqrt(len(each)))));print('per sector cos',each[:,0].round(1),'sin',each[:,1].round(1))
Ps=np.r_[np.linspace(1.2,1.70,50),np.linspace(1.93,3.2,70)];A=np.array([ring(P)[0] for P in Ps]);print('other periods (120): rms cos %.2f sin %.2f, max |.| %.1f'%(A[:,0].std(),A[:,1].std(),abs(A).max()));print('expected: star A +9.1 cos, star B -15 cos, third star 0')
for lab,sel in(('six strongest',[0,1,2,3,6,7]),('low f<10',[k for k in range(len(Fb)) if Fb[k]<10]),('high f>10',[k for k in range(len(Fb)) if Fb[k]>=10]),('14.154 alone',[int(np.argmin(abs(Fb-14.1542)))]),('11.728 alone',[int(np.argmin(abs(Fb-11.728)))])):
    q,e,each=ring(P0,sel);A=np.array([ring(P,sel)[0] for P in Ps[::4]]);print('  %-14s cos %6.2f sin %6.2f  +- %.2f (from other periods %.2f)'%(lab,*q,e[0],A.std()))
# eclipse test: strength of the pulses (common factor) in windows of orbital phase
def strength(lo,hi,sel=None):
    num=den=0;bl=[]
    for s,t,y in L:
        o=O[s];ph=((t-T0-D[s])/P0+.25)%1-.25;m=o['k']&(ph>=lo)&(ph<hi);r=o['r']+o['pu'];idx=range(len(Fb)) if sel is None else sel;pu=sum(o['qp'][2*j]*np.cos(2*np.pi*Fb[j]*(t-2800.))+o['qp'][2*j+1]*np.sin(2*np.pi*Fb[j]*(t-2800.)) for j in idx);ot=o['pu']-pu
        cyc=np.floor((t-T0-D[s])/P0+.25)
        for c in np.unique(cyc[m]):
            k=m&(cyc==c)
            if k.sum()>40:
                X=np.c_[np.ones(k.sum()),t[k]-t[k].mean(),pu[k]];w=(r-ot)[k];Q=np.linalg.qr(X[:,:2])[0];a=X[:,2]-Q@(Q.T@X[:,2]);b=w-Q@(Q.T@w);bl.append((a@b,a@a))
    bl=np.array(bl);v=bl[:,0].sum()/bl[:,1].sum();rng=np.random.default_rng(0);bs=[(lambda j:bl[j,0].sum()/bl[j,1].sum())(rng.integers(0,len(bl),len(bl))) for _ in range(500)];return v,np.std(bs),len(bl)
print('light level: outside %.3f main eclipse min %.3f second %.3f'%(M.max(),M.min(),M[(abs((g-T0)/P0%1-.5)<.05)].min()))
for lab,lo,hi in(('main eclipse, middle',-.03,.03),('main eclipse, all',-.065,.065),('outside',.12,.38),('outside 2',.62,.75),('second eclipse',.44,.56)):
    print('  strength %-22s %.3f +- %.3f  (%d passages)'%((lab,)+strength(lo,hi)),'| six strongest %.3f +- %.3f'%strength(lo,hi,[0,1,2,3,6,7])[:2])
