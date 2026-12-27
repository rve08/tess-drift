import sys,os,ctypes,json,pickle,warnings;warnings.filterwarnings('ignore');sys.path[:0]=['/root/work/code']
from common import *
from astropy.time import Time
HERE='/root/work/'
T_LAUNCH=1324.5            # BTJD; TESS sector 1 starts at 1325.3
Y0=-136.5;YE=[Y0+365.25*k for k in range(7)]   # Gaia observing years: 1-4 lie before TESS, 5-6 overlap with it
S0=dict(p=1.0,s=1.0);SPR=0.10;KAPPA=0.005       # depth-scale prior and extra error (fraction of the local depth); set from the control stars
_T=pd.read_csv(U+'teams/claude/shared/templates.csv')
FT={}
for (t,ty),d in _T.groupby(['tic','type']):FT.setdefault(int(t),{})[ty]=(float(d.T0_btjd_tdb.iloc[0]),float(d.period_d.iloc[0]),d.hours_from_mid_eclipse.values/24,d.relative_flux.values)
_c=HERE+'data/ctrl.pkl'
if os.path.exists(_c):
    for t,o in pickle.load(open(_c,'rb')).items():
        if o['T'] and not isinstance(o['T'],str):
            z={}
            for ty in 'ps':
                r=[x for x in o['T'] if x[1]==ty]
                if r:T0,P=o['ck'][ty][0],o['ck'][ty][1];z[ty]=(T0,P,np.array([x[4] for x in r])/24,np.array([x[5] for x in r]))
            FT.setdefault(int(t),z)
def ph(t,T0,P):return (t-T0+P/2)%P-P/2
class Tpl:
    def __init__(s,T0,P,x,f):
        s.T0,s.P=T0,P;W=min(-x[0],x[-1]);s.W=W;g=np.linspace(-W,W,241);y=np.interp(g,x,f)
        k=np.array([-3,12,17,12,-3])/35.;ys=np.convolve(np.pad(y,2,mode='edge'),k,'valid')            # light smoothing (quadratic, 5 points)
        s.x=g;s.D=1-ys;s.depth=float(s.D.max());c=int(np.argmax(np.where(np.abs(g)<.6*W,s.D,-1)));a=b=c;lv=.03*s.depth
        while a>0 and s.D[a]>lv:a-=1
        while b<240 and s.D[b]>lv:b+=1
        s.hw=float(max(-g[a],g[b]))
    def __call__(s,x):return np.interp(x,s.x,s.D,left=0,right=0)
def gaia_raw(tic,band='g'):
    fn=HERE+f'gaia/{tic}.csv'
    if not os.path.exists(fn) or os.path.getsize(fn)<50:return None
    d=pd.read_csv(fn);t=d[band+'_obs_time'].values.astype(float);f=d[band+'_flux'].values.astype(float);e=d[band+'_flux_error'].values.astype(float)
    q=np.isfinite(t)&np.isfinite(f)&np.isfinite(e)&(f>0)&(e>0);t,f,e=t[q],f[q],e[q]
    if len(t)==0:return None
    o=np.argsort(t);t,f,e=t[o],f[o],e[o];b=Time(t+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    keep=np.ones(len(t),bool)
    for i in range(1,len(t)):                                        # the same scan can appear twice (double detection of a bright star)
        if b[i]-b[i-1]<1e-3:
            j=i if e[i]/f[i]>e[i-1]/f[i-1] else i-1
            keep[j]=False
    rel=e/f;keep&=rel<max(.005,6*np.median(rel));B=np.full(len(d),np.nan);g_,b_,r_=[d[k+'_flux'].values.astype(float) for k in('g','bp','rp')]
    with np.errstate(all='ignore'):c=np.log(g_)-.5*(np.log(b_)+np.log(r_))
    c=c[q][o];m=np.nanmedian(c);sd=1.4826*np.nanmedian(np.abs(c-m));keep&=~(np.abs(c-m)>max(5*sd,.02))     # G does not match BP and RP: light of a neighbour in the window
    return b[keep],f[keep]/np.median(f[keep]),rel[keep]
def harm(phi,n):return np.stack([np.ones_like(phi)]+[g(2*np.pi*k*phi) for k in range(1,n+1) for g in(np.cos,np.sin)],1)
def star(tic,use,band='g',shift=None,margin=None):
    """use: 'ps' (secondaries follow primaries) or 'p'. shift: optional function that plants a delay (s) at time t"""
    R=gaia_raw(tic,band)
    if R is None or tic not in FT or 'p' not in FT[tic]:return None
    t,f,rel=R;
    if shift is not None:t=t+shift(t)/86400
    tp={ty:Tpl(*FT[tic][ty]) for ty in 'ps' if ty in FT[tic]};oc=TM[(TM.tic==tic)];mg=margin if margin is not None else max(.02,1.5*np.abs(oc.oc_seconds[oc.type=='p']).max()/86400);mg=min(mg,.12*tp['p'].P)
    x={ty:ph(t,v.T0,v.P) for ty,v in tp.items()};out=np.ones(len(t),bool)
    for ty,v in tp.items():out&=np.abs(x[ty])>min(1.05*v.hw+mg,.2*v.P)
    if 's' not in tp:out&=np.abs(ph(t,tp['p'].T0+tp['p'].P/2,tp['p'].P))>tp['p'].hw
    phi=x['p']/tp['p'].P;nh=2 if out.sum()>=25 else 1 if out.sum()>=12 else 0
    if out.sum()<6:return None
    k=out.copy()
    for _ in range(8):
        M=harm(phi[k],nh);w=1/np.hypot(rel[k],.002);b=np.linalg.lstsq(M*w[:,None],f[k]*w,rcond=None)[0];r=f-harm(phi,nh)@b;s=1.4826*np.median(np.abs(r[k]-np.median(r[k])));k2=out&(np.abs(r)<4*max(s,5e-4))
        if (k2==k).all():break
        k=k2
    res=r[k];g=np.linspace(0,.06,1201);L=[(np.log(rel[k]**2+q*q)+res**2/(rel[k]**2+q*q)).sum() for q in g];jit=float(g[int(np.argmin(L))])
    X=np.full((len(t),2),9.);Y=np.full(len(t),np.nan);Ty=np.zeros(len(t),int)
    for i,ty in enumerate('ps'):
        if ty not in tp:continue
        v=tp[ty];lo=1.25*v.hw if 1.25*v.hw<v.W*.9 else .8*v.W;q=np.concatenate([np.linspace(-v.W,-lo,12),np.linspace(lo,v.W,12)]);pc=(x['p'][0]-x[ty][0])/tp['p'].P   # phase offset between the two clocks
        B=harm(q/v.P+pc,nh)@b;ln=np.polyfit(q,B,1);m=np.abs(x[ty])<min(1.05*v.hw+mg,v.W*.98+0)
        if ty not in use:Ty[m]=-1;continue                             # unused secondary eclipse: leave these points out
        m&=Ty==0;Ty[m]=i+1;Y[m]=1-f[m]/np.polyval(ln,x[ty][m]);X[m,i]=x[ty][m]
    m=Ty>0;o=dict(tic=tic,rej=float(1-k.sum()/out.sum()),t=t[m],x=X[m],y=Y[m],ty=Ty[m],tp=tp,jit=jit,rel=float(np.median(rel)),n=len(t),nout=int(k.sum()),base=b,nh=nh,all=(t,f,rel,phi,out,k),use=use)
    o['relm']=rel[m];o['v']=rel[m]**2+jit**2+(KAPPA*np.clip(o['y'],0,None))**2
    c=np.zeros(m.sum(),int);tt=o['t'];
    for i in range(1,len(tt)):c[i]=c[i-1]+(tt[i]-tt[i-1]>10)
    o['c']=c;return o
def slopes(o,delta=0.,sc=(1.,1.)):
    """model dip and its change per second of delay, for delay values delta (scalar or per point)"""
    d=np.broadcast_to(delta,o['t'].shape)/86400.;m=np.zeros(len(d));g=np.zeros(len(d))
    for i,ty in enumerate('ps'):
        q=o['ty']==i+1
        if q.any():v=o['tp'][ty];xx=o['x'][q,i]-d[q];h=2e-4;m[q]=sc[i]*v(xx);g[q]=-sc[i]*(v(xx+h)-v(xx-h))/(2*h)/86400
    return m,g
def fit_scales(o,delta):
    m,_=slopes(o,delta);s=[S0['p'],S0['s']];w=1/o['v']
    for i in(0,1):
        q=o['ty']==i+1
        if q.any():s[i]=float(((w*m*o['y'])[q].sum()+S0['ps'[i]]/SPR**2)/((w*m*m)[q].sum()+1/SPR**2))
    return s
def yearly(o,only=None,lim=None,edges=YE):
    """delay per Gaia observing year; depth scale and delays fitted together. only: restrict to 'p' or 's'"""
    if only:q=o['ty']==('ps'.index(only)+1);o={**o,**{k:o[k][q] for k in('t','x','y','ty','v','c')}}
    n=len(edges)-1;yr=np.clip(np.digitize(o['t'],edges)-1,0,n-1);v0=o['tp']['p'];lim=lim or min(.9*v0.hw,.12*v0.P)*86400;G=np.arange(-lim,lim+1,max(5.,lim/400));w=1/o['v'];best=None
    if len(o['t'])==0:return [dict(year=k+1,n=0) for k in range(n)],(1,1)
    for s0 in((1.,1.),(.9,.9),(1.1,1.1)):
        s=list(s0);d=np.zeros(n);prev=None
        for it in range(25):
            C=np.stack([((o['y']-slopes(o,g,s)[0])**2*w) for g in G]);tot=0
            for k in range(n):
                q=yr==k
                if q.any():c=C[:,q].sum(1);d[k]=G[int(c.argmin())];tot+=c.min()
            s=fit_scales(o,d[yr]);
            if prev is not None and np.allclose(prev,np.r_[d,s],atol=1e-6):break
            prev=np.r_[d,s]
        tot+=sum((a-1)**2/SPR**2 for a in s)
        if best is None or tot<best[0]:best=(tot,d.copy(),list(s))
    _,d,s=best;out=[]
    for _ in range(12):                                            # Gauss-Newton polish of delays and depth scales together
        m,g=slopes(o,d[yr],s);A=np.zeros((len(m),n+2));A[np.arange(len(m)),yr]=g
        for i in(0,1):q=o['ty']==i+1;A[q,n+i]=m[q]/s[i]
        H=(A*w[:,None]).T@A;H[range(n),range(n)]+=1e-12;H[n,n]+=1/SPR**2;H[n+1,n+1]+=1/SPR**2;b=(A*w[:,None]).T@(o['y']-m);b[n]+=(1-s[0])/SPR**2;b[n+1]+=(1-s[1])/SPR**2
        st=np.linalg.solve(H,b);st[:n]=np.clip(st[:n],-60,60);d=d+st[:n];s=[s[0]+st[n],s[1]+st[n+1]]
        if np.abs(st[:n]).max()<.01:break
    V=np.linalg.inv(H);m,g=slopes(o,d[yr],s);C=np.stack([((o['y']-slopes(o,h,s)[0])**2*w) for h in G])
    for k in range(n):
        q=yr==k
        if not q.any():out.append(dict(year=k+1,n=0));continue
        inf=(g[q]**2*w[q]);c=C[:,q].sum(1);far=np.abs(G-d[k])>max(300,4*np.sqrt(V[k,k]));alt=float(c[far].min()-((o['y']-m)[q]**2*w[q]).sum()) if far.any() else 99
        out.append(dict(year=k+1,n=int(q.sum()),n_in=int((inf>.1*inf.max()).sum()) if inf.max()>0 else 0,t=float((o['t'][q]*inf).sum()/max(inf.sum(),1e-30)),d=float(d[k]),e=float(np.sqrt(V[k,k])),chi=float(((o['y']-m)[q]**2*w[q]).sum()),alt=alt))
    return out,tuple(s)
# ---- model comparison (C code)
L=ctypes.CDLL(HERE+'code/smc.so');dp=np.ctypeslib.ndpointer(np.float64,flags='C');ip=np.ctypeslib.ndpointer(np.int32,flags='C')
L.run.argtypes=[ctypes.c_int,dp,dp,dp,ip,ctypes.c_double,ctypes.c_int,dp,dp,dp,dp,ip,ip,ip,ctypes.c_int,dp,dp]+[ctypes.c_double]*5+[ctypes.c_int]*4+[ctypes.c_uint64,dp,dp,dp,dp];L.run.restype=ctypes.c_int
L.curve.argtypes=[ctypes.c_int,ctypes.c_double,ctypes.c_int,dp,ctypes.c_int,dp,dp]
L.eval_gaia.argtypes=[ctypes.c_int,dp,dp,dp,dp,ip,ip,ip,ctypes.c_int,dp,dp]+[ctypes.c_double]*5+[ctypes.c_int]*2+[ctypes.c_double,ctypes.c_int,dp,dp]
A=lambda a,ty=np.float64:np.ascontiguousarray(a,dtype=ty)
def tess(tic,use,shift=None):
    d=TM[(TM.tic==tic)&TM.type.isin(list(use))];y=d.oc_seconds.values+(shift(d.time_btjd.values) if shift is not None else 0);return d.time_btjd.values.astype(float),y.astype(float),np.hypot(d.err_seconds.values,5.),(d.type=='s').values.astype(int)
def tabs(o):
    N=1201;W=[o['tp'][ty].W if ty in o['tp'] else .1 for ty in 'ps'];T=[o['tp'][ty](np.linspace(-w,w,N)) if ty in o['tp'] else np.zeros(N) for ty,w in zip('ps',W)];return N,A(T[0]),A(T[1]),float(W[0]),float(W[1])
MODEL=dict(S=(0,1),R=(0,0),D=(1,0),W=(2,0))
def smc(T,o,m,np_=2000,sw=5,seed=1,s0=(1.,1.)):
    t,y,e,s=T;md,qp=MODEL[m];tref=float(t.mean());X=np.zeros((np_,10));Z=np.zeros(3);mid=np.zeros((np_,10));ac=np.zeros(3)
    if o is None:g=0;ar=[A([0.]),A([0.,0.]),A([0.]),A([1.]),A([0],np.int32),A([0],np.int32),A([0],np.int32)];tb=(2,A([0.,0.]),A([0.,0.]),.1,.1)
    else:g=len(o['t']);ar=[A(o['t']),A(o['x']),A(o['y']),A(o['v']),A(o['ty'],np.int32),A(o['c'],np.int32),A(o['t']<T_LAUNCH,np.int32)];tb=tabs(o)
    n=L.run(len(t),A(t),A(y),A(e**2),A(s,np.int32),tref,g,*ar,*tb,s0[0],s0[1],SPR,md,qp,np_,sw,seed,X,Z,mid,ac);return dict(Z=Z,X=X,mid=mid,acc=ac,steps=n,tref=tref,model=md)
def curves(r,t,which='X'):
    O=np.zeros((len(r[which]),len(t)));L.curve(r['model'],r['tref'],len(r[which]),A(r[which]),len(t),A(t),O);return O
