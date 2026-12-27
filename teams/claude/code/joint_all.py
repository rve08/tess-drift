# Stage 2: for every star with odd timing or a velocity lead, fit eclipse times and Gaia velocities with one outer orbit.
# Test that cannot be tuned: if Gaia sees a star of the pair, the velocity curve must equal c * d(delay)/dt: ratio +1, same angle.
# If Gaia sees the third star, the ratio is negative (minus the mass ratio pair/third star) and the angle still matches.
# DECISION RULE (fixed before running on all stars): "both agree" needs all of
#   timing improves by dBIC>20 over a line, velocities improve by dBIC>10 over the inner orbit alone, both at the SHARED orbit;
#   forcing one shared orbit costs < 16 in chi2 compared with separate orbits (4 shared parameters, about p=0.003);
#   ratio within 3 sigma of +1, or negative.
import csv,json,sys,os,pickle,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import rvs_search as rs
from scipy.optimize import least_squares
from multiprocessing import Pool
C=299792.458
TM={}
for f in('claude/times.csv','claude/times_extended.csv'):
    for r in csv.DictReader(open(f)):TM.setdefault(r['tic'],[]).append((r['type']=='s',int(r['sector']),float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds'])))
def kep(t,P,e,Tp):
    M=2*np.pi*(((t-Tp)/P+.5)%1-.5);E=M+e*np.sin(M)
    for _ in range(30):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def basis(t,P,e,Tp,kind):
    E=kep(t,P,e,Tp);c,s=np.cos(E),np.sin(E);b=np.sqrt(1-e*e)
    if kind=='t':return np.stack([c-e,b*s],-1)                      # delay = A(sin w * first + cos w * second)
    d=1-e*c;return np.stack([(c-e)/d+e,-b*s/d],-1)                  # velocity = K(cos w * first + sin w * second)
def lsq(D,y,w):
    c,*_=np.linalg.lstsq(D*w[:,None],y*w,rcond=None);r=(y-D@c)*w;return c,r
def jitter(r,e,lo=0.,hi=60.):
    g=np.r_[0,np.geomspace(max(hi/600,1e-3),hi,120)];S=e[None]**2+g[:,None]**2;return g[np.argmin((np.log(S)+r[None]**2/S).sum(1))]
class Star:
    def __init__(s,tic):
        s.tic=tic;T=TM.get(tic,[]);s.sec=np.array([x[0] for x in T],bool);s.tt=np.array([x[2] for x in T]);s.oc=np.array([x[3] for x in T]);s.oe=np.hypot([x[4] for x in T],5.)
        d=rs.load(tic);s.tv,s.v,s.ve=d if d is not None else (np.zeros(0),)*3;s.Pin=rs.P0[tic]
        s.nt,s.nv=len(s.tt),len(s.tv);x=(s.tt-s.tt.mean())/1000 if s.nt else s.tt;s.x=x
        s.Dt=np.c_[~s.sec,s.sec,x*~s.sec,x*s.sec].astype(float) if s.nt else np.zeros((0,4));s.Dt=s.Dt[:,s.Dt.any(0)] if s.nt else s.Dt
        ph=2*np.pi*s.tv/s.Pin;best=None
        for H in range(0,4):
            if s.nv<8+2*H:break
            D=np.column_stack([np.ones(s.nv)]+[g(k*ph) for k in range(1,H+1) for g in(np.cos,np.sin)]);j=0
            for _ in range(6):c,r=lsq(D,s.v,1/np.hypot(s.ve,j));j=jitter(s.v-D@c,s.ve,hi=150)
            sg=np.hypot(s.ve,j);L=(((s.v-D@c)/sg)**2+2*np.log(sg)).sum()+(D.shape[1]+1)*np.log(s.nv)
            if best is None or L<best[0]:best=(L,H,D,j)
        s.H,s.Dv,s.jv0=(best[1],best[2],best[3]) if best else (0,np.ones((s.nv,1)),0)
    def chi(s,P,e,Tp,jt,jv,parts=False):
        o=[];
        if s.nt:
            B=basis(s.tt,P,e,Tp,'t');c,r=lsq(np.c_[s.Dt,B],s.oc,1/np.hypot(s.oe,jt));o.append((r@r,c))
        if s.nv:
            B=basis(s.tv,P,e,Tp,'v');c,r=lsq(np.c_[s.Dv,B],s.v,1/np.hypot(s.ve,jv));o.append((r@r,c))
        return o
    def shared(s,q,jt,jv,use='tv',full=False):
        P,e,Tp,w=q;R=[];CC=[]
        if 't' in use:
            B=basis(s.tt,P,e,Tp,'t')@np.array([np.sin(w),np.cos(w)]);W=1/np.hypot(s.oe,jt);c,r=lsq(np.c_[s.Dt,B],s.oc,W);R.append(r);CC.append(c)
        if 'v' in use:
            B=basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)]);W=1/np.hypot(s.ve,jv);c,r=lsq(np.c_[s.Dv,B],s.v,W);R.append(r);CC.append(c)
        return (np.concatenate(R),CC) if full else np.concatenate(R)
def scan(s,use,jt,jv,Pmin=40,Pmax=4000):
    """coarse search over period, eccentricity and phase; separate angles and amplitudes; returns the best few"""
    tmin=min([a.min() for a in(s.tt,s.tv) if len(a)]);tmax=max([a.max() for a in(s.tt,s.tv) if len(a)]);T0=np.ptp(s.tt) if use=='t' else np.ptp(s.tv) if use=='v' else tmax-tmin
    f=np.arange(1/Pmax,1/Pmin,.15/T0);out=[]
    sets=[]
    if 't' in use:w=1/np.hypot(s.oe,jt);sets.append((s.tt,s.Dt,s.oc,w,'t'))
    if 'v' in use:w=1/np.hypot(s.ve,jv);sets.append((s.tv,s.Dv,s.v,w,'v'))
    pre=[]
    for t,D,y,w,k in sets:
        Q=np.linalg.qr(D*w[:,None])[0];r=y*w-Q@(Q.T@(y*w));pre.append((t,Q,r,w,k,r@r))
    for e in(0,.2,.4,.6,.8):
        for p in([0] if e==0 else np.arange(0,1,1/14)):
            gain=np.zeros(len(f))
            for t,Q,r,w,k,_ in pre:
                Pp=1/f[:,None];Tp=tmin+p*Pp;M=2*np.pi*((((t[None]-Tp)/Pp)+.5)%1-.5);E=M+e*np.sin(M)
                for _i in range(12):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
                c,sn=np.cos(E),np.sin(E);b=np.sqrt(1-e*e);d=1-e*c
                X,Y=((c-e),b*sn) if k=='t' else ((c-e)/d+e,-b*sn/d)
                X=X*w;Y=Y*w;X=X-(X@Q)@Q.T;Y=Y-(Y@Q)@Q.T
                n=np.sqrt((X*X).sum(1))+1e-9;X=X/n[:,None];Y=Y-(X*Y).sum(1)[:,None]*X;m=np.sqrt((Y*Y).sum(1));Y=np.where(m[:,None]>1e-2*n[:,None],Y/(m[:,None]+1e-12),0)
                gain+=(X@r)**2+(Y@r)**2
            for i in np.argsort(-gain)[:3]:out.append((gain[i],1/f[i],e,tmin+p/f[i]))
    out.sort(reverse=True);keep=[]
    for g in out:
        if all(abs(np.log(g[1]/k[1]))>.04 for k in keep):keep.append(g)
        if len(keep)==5:break
    return keep
def refine(s,use,jt,jv,starts):
    best=None
    for _,P,e,Tp in starts:
        for e0 in {min(e+.05,.85),.3}:
            o=s.chi(P,e0,Tp,jt,jv);c=o[0][1][-2:] if 't' in use else o[-1][1][-2:];w=np.arctan2(c[0],c[1]) if 't' in use else np.arctan2(c[1],c[0])
            for w0 in((w,) if 't' in use else (w,w+np.pi)):
                try:r=least_squares(s.shared,[P,e0,Tp,w0],args=(jt,jv,use),bounds=([P*.7,0,Tp-P,-20],[P*1.4,.93,Tp+P,20]),x_scale=[P*.02,.1,P*.05,.3],max_nfev=80)
                except Exception:continue
                if best is None or r.cost<best.cost-1e-6:best=r
    return best
def analyse(tic):
    s=Star(tic);o=dict(tic=tic,Pin=s.Pin,nt=s.nt,nv=s.nv,H=s.H)
    if s.nt<9 or s.nv<10:o['note']='too few points';return o
    jt=8.;jv=max(s.jv0*.3,.5)
    # separate fits first, with their own scatter
    for use in('t','v'):
        for _ in range(3):
            b=refine(s,use,jt,jv,scan(s,use,jt,jv)[:3])
            if b is None:o['note']='no fit';return o
            r,CC=s.shared(b.x,jt,jv,use,True)
            if use=='t':jt=np.clip(jitter(r*np.hypot(s.oe,jt),s.oe,hi=400),3,None)
            else:jv=np.clip(jitter(r*np.hypot(s.ve,jv),s.ve,hi=60),.2,None)
        o[use]=dict(P=b.x[0],e=b.x[1],w=np.degrees(b.x[3])%360,chi=2*b.cost)
    c0t=(lsq(s.Dt,s.oc,1/np.hypot(s.oe,jt))[1]**2).sum();c0v=(lsq(s.Dv,s.v,1/np.hypot(s.ve,jv))[1]**2).sum()
    st=scan(s,'tv',jt,jv)+[(0,o['t']['P'],o['t']['e'],s.tt.min()),(0,o['v']['P'],o['v']['e'],s.tt.min())]
    b=refine(s,'tv',jt,jv,st);r,CC=s.shared(b.x,jt,jv,'tv',True);rt,rv=r[:s.nt],r[s.nt:];P,e,Tp,w=b.x;A,K=CC[0][-1],CC[1][-1]
    if A<0:A,K,w=-A,-K,w+np.pi
    Kp=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e));J=b.jac;cov=np.linalg.pinv(J.T@J);se=np.sqrt(np.diag(cov))
    # amplitude errors at the shared shape
    Bt=np.c_[s.Dt,basis(s.tt,P,e,Tp,'t')@np.array([np.sin(w),np.cos(w)])]/np.hypot(s.oe,jt)[:,None];Bv=np.c_[s.Dv,basis(s.tv,P,e,Tp,'v')@np.array([np.cos(w),np.sin(w)])]/np.hypot(s.ve,jv)[:,None]
    sA=np.sqrt(np.linalg.pinv(Bt.T@Bt)[-1,-1]);sK=np.sqrt(np.linalg.pinv(Bv.T@Bv)[-1,-1]);ratio=K/Kp;sr=abs(ratio)*np.hypot(sA/A,sK/max(abs(K),1e-9))
    dT=c0t-(rt@rt)-5*np.log(s.nt);dV=c0v-(rv@rv)-5*np.log(s.nv);cost=2*b.cost-o['t']['chi']-o['v']['chi']
    span=max(s.tt.max(),s.tv.max())-min(s.tt.min(),s.tv.min())
    o.update(P=P,eP=se[0],e=e,ee=se[1],Tp=Tp,w=np.degrees(w)%360,A=A,sA=sA,K=K,sK=sK,Kpred=Kp,ratio=ratio,sratio=sr,dBIC_t=dT,dBIC_v=dV,cost=cost,jt=float(jt),jv=float(jv),chi_t=rt@rt,chi_v=rv@rv,cycles=span/P,fm=(A/499.0048)**3/(P/365.2569)**2)
    o['agree']=bool(dT>20 and dV>10 and cost<16 and (ratio<0 or abs(ratio-1)<3*sr));return o
if __name__=='__main__':
    T=sys.argv[1:]
    if not T:
        T=[r['tic'] for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/shared/flagged.csv'))];T+=[r['tic'] for r in json.load(open('data/rvs_search.json')) if r.get('p',1)<=.005 and r['tic'] not in T]
    with Pool(2) as p:R=[]; [R.append(r) for r in p.imap_unordered(analyse,T)]
    if not sys.argv[1:]:json.dump(R,open('data/joint_all.json','w'),default=float)
    for r in sorted(R,key=lambda r:(not r.get('agree',False),-r.get('dBIC_v',-99))):
        if 'P' not in r:print(r['tic'],r['nt'],r['nv'],r.get('note'));continue
        print(f"{r['tic']:>11} nt{r['nt']:3d} nv{r['nv']:3d} H{r['H']} | t {r['t']['P']:6.0f} e{r['t']['e']:.2f} | v {r['v']['P']:6.0f} e{r['v']['e']:.2f} | both {r['P']:7.1f}+-{r['eP']:5.1f} e{r['e']:.2f} A{r['A']:6.0f}s K{r['K']:6.2f} ratio {r['ratio']:6.2f}+-{r['sratio']:.2f} | dBIC t{r['dBIC_t']:7.0f} v{r['dBIC_v']:6.0f} cost {r['cost']:6.1f} cyc {r['cycles']:.1f} jt{r['jt']:.0f} jv{r['jv']:.1f} {'AGREE' if r['agree'] else ''}")
