"""Weights: speeds + positions + an eclipse clock made of Gaia's brightness and TESS (no ASAS-SN)"""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
from t4 import *
import t3
TS={}   # star -> (tic, lc folder)
LC={}   # star -> (t,mag)
def pts(n,pre=None,**k):
    """seconds late per ~250 days of Gaia visits against a constant beat"""
    t,m=LC[n];P=float(sl.BY[n]['P_in']);k=np.isfinite(m);t,m=t[k],m[k]-np.median(m[k]);t0=t.mean();x=t-t0;T=np.ptp(t);V=(pre(t)/86400 if pre else 0*t)
    f=1/P+np.arange(-1.5,1.5001,.02)/T;s=.01;w=np.ones(len(x))/s**2;H=4
    for it in range(4):
        b=(1e99,)
        for h in (2,3,4,5,6,8):
            if 2*h+4>len(x)/3: continue
            o,fb=scan(x,m,w,V,f,np.ones(1),h);v=len(x)*np.log(max(o[0],1e-9)/len(x))+(2*h+3)*np.log(len(x))
            if v<b[0]: b=(v,h,fb[0])
        H,fb=b[1],b[2];late=np.zeros(len(x))
        edges=np.floor((t-t.min())/250).astype(int);ids=[i for i in np.unique(edges) if (edges==i).sum()>=5]
        for _ in range(8):
            ph=tau*fb*(x-V-late);h=np.arange(1,H+1);Cx=np.cos(ph[:,None]*h);Sx=np.sin(ph[:,None]*h);X=np.c_[np.ones(len(x)),Cx,Sx];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@c;d=-((-Sx*h)@c[1:H+1]+(Cx*h)@c[H+1:])*tau*fb
            if it==3:
                for i in ids:
                    j=edges==i;a=np.sum(w[j]*d[j]**2);late[j]+=np.clip(np.sum(w[j]*d[j]*r[j])/a,-.01*P,.01*P)
        s=max(.0015,1.4826*np.median(abs(r-np.median(r)))*np.sqrt(len(x)/max(1,len(x)-2*H-3-len(ids)*(it==3))));w=1/s**2/(1+(r/s/3)**2)
    out=[]
    for i in ids:
        j=edges==i;a=w[j]*d[j]**2;v=late[j][0]*86400;tm=np.average(t[j],weights=a);out.append((tm,v+(pre(np.array([tm]))[0] if pre else 0),86400/np.sqrt(a.sum()),j.sum(),0))
    return np.array(out),1/fb,H,t0
def clock2(n,pre=None,tess=True,**k):
    g_,P,H,t0=pts(n,pre);L=g_
    if tess and n in TS:
        tic,fold=TS[n];r=sl.BY[n];x=t3.chunks(tic,P,float(r['ra']),float(r['dec']),fold);h=P*43200
        # same beat zero; unwrap around the wave (or around the Gaia points)
        import types
        def base(t): return pre(t) if pre else np.interp(t,g_[:,0],g_[:,1])
        # chunks() counts phase from 2600, pts() from t0: the difference is a constant offset, taken by the TESS column
        d=x[:,1]-base(x[:,0]);z=np.angle(np.mean(np.exp(1j*tau*d/h)))*h/tau;d=(d-z+h/2)%h-h/2;y=d+base(x[:,0]);L=np.r_[g_,np.c_[x[:,0],y,np.hypot(x[:,2],15),0*x[:,0]+1,1+0*x[:,0]]]
    L=L[np.argsort(L[:,0])]
    return dict(t=L[:,0],y=L[:,1],e=L[:,2],n=L[:,3],P=P,H=H,depth=0,N=len(L),band='G+TESS',tess=L[:,4])
class S2(sl.S):
    curve=False
    @property
    def O(s): return s._O
    @O.setter
    def O(s,v):
        f=s.c['tess']
        s._O=v if s.curve or f.sum()==0 else np.c_[v[:,:2],f]
def run(a):
    n,curve,tess=a[:3];S2.curve=curve;sl.S=S2;sl.clock=lambda tic,H=None,chunk=None,pre=None,P0=None:clock2(tic,pre,tess)
    try:
        o,s=sl.whole(n,say=False);o['c']={k:np.asarray(s.c[k]).tolist() for k in('t','y','e','tess','P')};return n,o
    except Exception as e:
        import traceback;return n,dict(fail=traceback.format_exc()[-600:])
def setup():
    """new stars and the known ones used as a check"""
    O=json.load(open(D+'second.json'));T=json.load(open(D+'tic.json'))
    for s in O:
        o=O[s]['t2']
        if 'p' not in o: continue
        n=f'nh{s}';sl.BY[n]=dict(gaia_dr4=n,tic=T[s]['tic'],P_in=M[s]['P_in'],ra=M[s]['ra'],dec=M[s]['dec']);LC[n]=light(s)
        if os.path.exists(f"{t3.L}{T[s]['tic']}"): TS[n]=(T[s]['tic'],t3.L)
        f=sl.G+f'cache/slide/{n}.npz';z=dict(np.load(f));p=o['p'];q=json.loads(str(z['sol']));b=dict(q=[p[0]*1000,p[1],p[3],p[2]])
        if q[0]!=b: z['sol']=json.dumps([b]+q[:3]);np.savez(f,**z)
    for t in '22042280 373241833 351246771 63562828 353265013 92628769'.split():
        z=np.load(sl.G+f"cache/slide/{sl.BY[t]['gaia_dr4']}.npz")['a'];LC[t]=(z[0],z[5])
        if os.path.exists(f'/home/claude/rv/sl/tess/lc/{t}'): TS[t]=(t,'/home/claude/rv/sl/tess/lc/')
setup()
