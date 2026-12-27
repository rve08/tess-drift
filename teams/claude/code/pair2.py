
"""second set of dips in the light of a known eclipsing pair; rule: RULE_hidden_second_pair.md"""
import sys,json,ctypes,os; sys.path.insert(0,'/home/claude/tess-drift/bulk')
from dsingle import *
from scipy.ndimage import median_filter
lib=ctypes.CDLL(W+'pair2/bls.so'); dp=np.ctypeslib.ndpointer(np.float64,flags='C'); ip=np.ctypeslib.ndpointer(np.int32,flags='C')
lib.bls.argtypes=[dp,dp,dp,ctypes.c_long,dp,ctypes.c_long,ctypes.c_double,ip,dp,ctypes.c_int,dp,dp,dp,ip]; lib.bls.restype=None
S={'DV Gru':(265613590,6509024934249557376,1,1.83),'TIC 55253556':(55253556,5546912746259067264,-1,1.55),'TIC 244685313':(244685313,2029046561868052992,-1,2.7),'TIC 158631654':(158631654,2102510053312028928,1,2.1),'V707 And':(396134795,2879521967035566208,-1,2.7),'CN Cir':(293599800,5878098391701351552,-1,2.2),'PW Cen':(208753258,5871360382642781952,1,1.6),'TIC 423519309':(423519309,2973607761141164672,-1,1.9),'TIC 307203556':(307203556,404498817346464768,-1,1.6),'TIC 298605890':(298605890,4552787933606840448,-1,1.7),'TIC 455725244':(455725244,1920862417342740096,1,3.8),'V1200 Cen':(166624433,6115326447825634816,1,2.4)}
LEN=np.array([2,4,6,8,12],np.int32); BIN=.5/24
def load(nm):
    tic,sid,sg,q=S[nm]; e=EB.loc[sid]; f0=float(e.frequency); z=quadcheck.get(tic,60); t,f,s=etv.prep(z); p,_=orbit(sid); lag=-sg*q*np.asarray(delay(p,t-BT),float)/86400        # the dark body's own delay
    return dict(nm=nm,t=t-BT,f=f,s=s,tc=t-BT-lag,f0=f0,tr=float(e.reference_time),p1=float(e.derived_primary_ecl_phase),p2=float(e.derived_secondary_ecl_phase) if np.isfinite(e.derived_secondary_ecl_phase) else float(e.derived_primary_ecl_phase)+.5,d1=float(e.derived_primary_ecl_duration),d2=float(e.derived_secondary_ecl_duration) if np.isfinite(e.derived_secondary_ecl_duration) else float(e.derived_primary_ecl_duration))
def clean(D,plant=None,step=15/1440):
    f=D['f']
    if plant: P,T0,dep,dur=plant; x=(D['tc']-T0)/P; x=np.abs(x-np.round(x))*P; f=f*(1-dep*np.clip((dur/2-x)/(.15*dur)+.5,0,1))
    O=[]
    for q in np.unique(D['s']):
        m=D['s']==q; t,y,tc=D['t'][m],f[m],D['tc'][m]; k=np.floor(t/step).astype(int); u,i,c=np.unique(k,return_inverse=True,return_counts=True); g=c>=max(1,.4*np.median(c)); tb=np.bincount(i,t)/c; tcb=np.bincount(i,tc)/c
        o=np.argsort(i,kind='stable'); st=np.r_[0,np.cumsum(c)[:-1]]; yb=np.array([np.median(y[o[a:a+n]]) for a,n in zip(st,c)]); tb,tcb,yb=tb[g],tcb[g],yb[g]
        if len(tb)<200: continue
        ph=((tb-D['tr'])*D['f0'])%1; nb=int(np.clip(1/D['f0']/(.5/24),24,120))
        for _ in range(2):                                          # the known pair's curve in this sector
            j=(ph*nb).astype(int)%nb; prof=np.array([np.median(yb[j==a]) if (j==a).sum()>2 else np.nan for a in range(nb)]); a=np.arange(nb); h=np.isfinite(prof); prof=np.interp(a,a[h],prof[h],period=nb); yb=yb/np.interp(ph*nb-.5,a,prof,period=nb)
        sh=0.
        cut=lambda p0,du:np.abs((ph-p0+.5)%1-.5)<min(.6*du,.09)+.004
        keep=~(cut(D['p1'],D['d1'])|cut(D['p2'],D['d2'])); tb,tcb,yb=tb[keep],tcb[keep],yb[keep]
        for seg in np.split(np.arange(len(tb)),np.flatnonzero(np.diff(tb)>.6)+1):
            if len(seg)<60: continue
            w=max(3,int(.8/step)|1); y2=yb[seg]/median_filter(yb[seg],w,mode='nearest'); g=(tb[seg]>tb[seg][0]+.2)&(tb[seg]<tb[seg][-1]-.2); sg=1.4826*np.median(np.abs(y2[g]-np.median(y2[g]))); y2=1-y2/np.median(y2[g]); g&=y2>-4*sg; O.append(np.c_[tcb[seg][g],y2[g],np.full(g.sum(),1/sg**2),np.full(g.sum(),q)])
    A=np.concatenate(O); A=A[np.argsort(A[:,0],kind='stable')]; return A
def red(A):                                                     # slow noise: scatter of whole stretches against plain averaging
    b=[]
    for L in LEN:
        d=L*BIN; k=np.floor(A[:,0]/d).astype(int); u,i,c=np.unique(k,return_inverse=True,return_counts=True); W_=np.bincount(i,A[:,2]); m=np.bincount(i,A[:,2]*A[:,1])/W_; g=c>=.6*np.median(c); z=m[g]*np.sqrt(W_[g]); b.append(max(1.,1.4826*np.median(np.abs(z-np.median(z)))))
    return np.array(b)
def grid(A,lo=.3,hi=15.,over=.35):
    T=np.ptp(A[:,0]); n=int(np.log(hi/lo)*T/(over*3/24)); return lo*np.exp(np.arange(n)*over*3/24/T)
def run_bls(A,P,beta):
    n=len(P); s,d,h=np.zeros(n),np.zeros(n),np.zeros(n); l=np.zeros(n,np.int32); C=lambda a:np.ascontiguousarray(a,dtype=np.float64); lib.bls(C(A[:,0]),C(A[:,1]),C(A[:,2]),len(A),C(P),n,BIN,LEN,C(beta),len(LEN),s,d,h,l); return s,d,h,l
def frac(P,Pin,tol=.005): return any(abs(P*b/(Pin*a)-1)<tol for a in range(1,7) for b in range(1,7))
def show(A,P,ph,L,beta):
    x=(A[:,0]/P-ph)%1*P; m=x<L*BIN; ep=np.floor(A[:,0]/P-ph).astype(int); o=[]
    H=[]; tm=np.median(A[:,0][m]) if m.any() else 0
    for g in (A[:,0]<=tm,A[:,0]>tm):
        a,b=m&g,(~m)&g
        if a.sum()<3 or b.sum()<3: H.append((0,0)); continue
        W1,W2=A[a,2].sum(),A[b,2].sum(); d=np.average(A[a,1],weights=A[a,2])-np.average(A[b,1],weights=A[b,2]); H.append((d,d*np.sqrt(W1*W2/(W1+W2))/beta[list(LEN).index(L)]))
    return dict(dips=len(np.unique(ep[m])),sectors=len(np.unique(A[m,3])),half1=(round(H[0][0]*100,3),round(H[0][1],1)),half2=(round(H[1][0]*100,3),round(H[1][1],1)))
if __name__=='__main__':
    names=sys.argv[1].split(',') if len(sys.argv)>1 else list(S); import time
    for nm in names:
        t0=time.time(); D=load(nm); Pin=1/D['f0']; A=clean(D); beta=red(A); P=grid(A); s,d,h,l=run_bls(A,P,beta); used=np.zeros(len(P),bool); out=[]; top=[]
        for _ in range(12):
            k=int(np.argmax(np.where(used,0,s))); r=dict(P=round(P[k],5),snr=round(s[k],1),depth_pct=round(d[k]*100,3),hours=float(l[k]*.5),pair_rhythm=frac(P[k],Pin),**show(A,P[k],h[k],int(l[k]),beta)); top.append(r); used|=np.abs(np.log(P/P[k]))<.004
        good=[r for r in top if not r['pair_rhythm']]; noise=max([r['snr'] for r in good] or [0]); rng=np.random.default_rng(5); rec={}
        for dep in (.001,.003,.01):
            n=0
            for _ in range(12):
                pp=np.exp(rng.uniform(np.log(.5),np.log(10))); B=clean(D,(pp,D['tc'].min()+rng.uniform(0,pp),dep,3/24)); bt=red(B); Q=np.concatenate([pp*f*np.linspace(.9985,1.0015,max(9,int(.003*pp*f*np.ptp(B[:,0])/(pp*f)/(.35*3/24)*1.0)+9)) for f in (1,.5,2)]); Q=Q[Q>.2]; ss=run_bls(B,Q,bt)[0]; n+=(ss.max()>=10)&(ss.max()>noise)
            rec['%.1f%%'%(dep*100)]=n
        print(json.dumps(dict(star=nm,pair=round(Pin,5),points=len(A),sectors=len(np.unique(A[:,3])),beta=[round(x,1) for x in beta],periods=len(P),back_of_12=rec,seconds=round(time.time()-t0)),default=float),flush=True)
        for r in top[:7]: print('    ',json.dumps(r,default=str),flush=True)
