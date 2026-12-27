# V548 Cyg: ranges for the shared orbit (blocks of sectors resampled), and what the two clocks say about the masses and the tilt
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh
from scipy.optimize import least_squares
r=sh.R[165310952][1];pri,sec=np.array(r['pri']),np.array(r['sec']);C=json.load(open('data/clock3.json'))['165310952'];Tpul,pul,ep,Sp=map(np.array,(C['T'],C['pul'],C['e_pul'],C['S']));AU=499.004784
def kep(M,e):
    E=M+e*np.sin(M)
    for _ in range(40):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def shape(t,P,e,w,Tp):E=kep(2*np.pi*(t-Tp)/P,e);return np.sqrt(1-e*e)*np.sin(E)*np.cos(w)+(np.cos(E)-e)*np.sin(w)
def res(q,p,s2,tq,yq,eq,Pfix=None):
    P,ec,es,Tp,Ap,Aq=q
    if Pfix:P=Pfix
    e=min(np.hypot(ec,es),.93);w=np.arctan2(es,ec);y=np.r_[p[:,2],s2[:,2]];n=np.r_[p[:,1],s2[:,1]];k=np.r_[np.zeros(len(p)),np.ones(len(s2))];s=np.r_[np.hypot(p[:,3]*86400,9.),np.hypot(s2[:,3]*86400,22.)]/86400
    d=y-Ap/86400*shape(y,P,e,w,Tp);X=np.c_[np.ones(len(y)),n,k]/s[:,None];c=np.linalg.lstsq(X,d/s,rcond=None)[0];z=d/s-X@c;d2=yq+Aq*shape(tq,P,e,w,Tp);X2=np.c_[np.ones(len(d2)),(tq-2800)/1000]/eq[:,None];c2=np.linalg.lstsq(X2,d2/eq,rcond=None)[0];return np.r_[z,d2/eq-X2@c2]
def fit(p,s2,tq,yq,eq,Pfix=None,starts=None):
    b=None
    for st in starts:
        try:S=least_squares(res,st,x_scale=[40,.05,.05,60,20,40],loss='soft_l1',args=(p,s2,tq,yq,eq,Pfix),max_nfev=200)
        except Exception:continue
        if b is None or S.cost<b.cost:b=S
    return b
B=json.load(open('data/v548_fits.json'));ST=[b[1:] for b in B[:6]];ST+=[[2300,-.1,-.6,ST[0][3],480,940],[1850,-.35,-.1,ST[0][3]-60,640,1250]]
def derive(P,Ap,Aq):a1,a2=Ap/AU,Aq/AU;M=(a1+a2)**3/(P/365.25)**2;return M*a2/(a1+a2),M*a1/(a1+a2)      # pair and third star, times sin^3 i
for nm,Pf in(('period free',None),('period 5.50 yr (Zhu 2016)',2008.9)):
    S=fit(pri,sec,Tpul,pul,ep,Pf,ST);q=S.x;e=np.hypot(q[1],q[2]);P=Pf or q[0];mp,mt=derive(P,q[4],q[5]);print('%s: P %.0f d, e %.2f, pair %.0f s, pulsating star %.0f s, ratio %.2f, chi2 %.0f for %d, M_pair sin3i %.3f M_third sin3i %.3f'%(nm,P,e,q[4],q[5],q[5]/q[4],np.sum(S.fun**2),len(S.fun)-10,mp,mt))
    rng=np.random.default_rng(1);U=np.unique(pri[:,0]);G=[];best=q.copy();best[0]=P
    for _ in range(150):
        # wiggle every point by its error, errors enlarged to the real scatter; pulses likewise
        f1=1.25;p=pri.copy();p[:,2]+=rng.normal(size=len(p))*np.hypot(p[:,3]*86400,9.)*f1/86400;s2=sec.copy();s2[:,2]+=rng.normal(size=len(s2))*np.hypot(s2[:,3]*86400,22.)*f1/86400
        for u in U:o=rng.normal()*4/86400;p[p[:,0]==u,2]+=o;s2[s2[:,0]==u,2]+=o      # 4 s per sector for spots and clock
        T=fit(p,s2,Tpul,pul+rng.normal(size=len(pul))*np.hypot(ep,25),ep,Pf,[best,best*np.array([1.06,1,1.2,1,.95,.95]),best*np.array([.95,1,.8,1,1.1,1.1])])
        if T is None:continue
        x=T.x;PP=Pf or x[0];G.append((PP,np.hypot(x[1],x[2]),x[4],x[5],x[5]/x[4],*derive(PP,x[4],x[5])))
    G=np.array(G);lo,md,hi=np.percentile(G,[16,50,84],axis=0)
    for i,n in enumerate(('period d','stretch e','pair s','pulsating star s','mass ratio pair/third','pair mass x sin3i','third mass x sin3i')):print('   %-24s %.3f (%.3f to %.3f)'%(n,md[i],lo[i],hi[i]))
    for Mp in(3.0,3.5,4.0,4.66):s=(G[:,5]/Mp)**(1/3);i=np.degrees(np.arcsin(np.clip(s,0,1)));a,b,c=np.percentile(i,[16,50,84]);print('   pair of %.2f Suns: third star %.2f Suns, outer orbit %.0f deg from face-on (%.0f to %.0f)'%(Mp,Mp/np.median(G[:,4]),b,a,c))
    if Pf:json.dump(dict(q=[P,*map(float,q[1:])]),open('data/v548_best.json','w'))
