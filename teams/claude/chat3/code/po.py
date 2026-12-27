"""claude3: one hidden star for eclipse times + Gaia velocities + Gaia positions. Follows RULE_pulled_orbits.md"""
import sys,json,pickle,os,numpy as np;sys.path.insert(0,'/home/claude/work/wob');sys.path.insert(0,'/home/claude/work/gd')
from scipy.optimize import least_squares
from j102 import loadpos,loadrv,C_AU_S
import ctypes
_l=ctypes.CDLL('/home/claude/work/gd/gr.so');_p=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_double));_c=lambda a:np.ascontiguousarray(a,float)
def kep(M,e):
    M=_c(M);E=np.empty_like(M);_l.kepv(len(M),_p(M),ctypes.c_double(e),_p(E));return E
KM=149597870.7/86400;YR=365.25;I=json.load(open('/home/claude/work/gd/ids13.json'))
L9='142618244 140736015 336434532 307488184 441804888 82580956 280321964 359552377 260003467'.split()
def times(tic):
    f=f'/home/claude/work/gd/tm_{tic}.pkl'
    if not os.path.exists(f):
        os.chdir('/home/claude/work/wob');import gtest;o=gtest.timing(tic);m=gtest.merged(o);pickle.dump(dict(P=o['P'],m=m),open(f,'wb'));os.chdir('/home/claude/work/gd')
    d=pickle.load(open(f,'rb'));a=[(t,y,max(e,1.),k) for k in(0,1) if k in d['m'] and len(d['m'][k][0])>=5 for _,t,y,e in zip(*d['m'][k])]
    a=np.array(a)
    return d['P'],a
class S:
    def __init__(s,tic,gaia=None,mode=None):
        s.Pin,s.T=times(tic);g=I[gaia or tic]['source_id'];s.PV=times(gaia)[0] if gaia else s.Pin
        s.V=loadrv(g);s.W=loadpos(g);s.nv=len(s.V)
        k=[s.T[:,3]==q for q in(0,1) if (s.T[:,3]==q).any()];s.At=np.c_[tuple(k)+((s.T[:,0]-2700)/1000,)].astype(float)
        if s.nv<11 or (gaia or tic)=='140736015':s.V=s.V[:0]
        ph=2*np.pi*s.V[:,0]/s.PV if len(s.V) else np.zeros(0);s.ph=ph
        W=s.W;s.sn,s.cs=np.sin(W[:,1]),np.cos(W[:,1]);y=(W[:,0]-1200)/YR;s.Ap=np.c_[s.sn,s.cs,W[:,2],y*s.sn,y*s.cs];s.yr=y;f_=2*np.pi*W[:,0]/s.PV;s.In=np.c_[np.sin(f_)*s.sn,np.sin(f_)*s.cs,np.cos(f_)*s.sn,np.cos(f_)*s.cs]
        s.jt=s.jv=s.jp=0.;s.kin();s.mode=None;s.mode=mode or ('A' if tic=='140736015' else None) or ('A' if s.K[0]>5 and s.K[0]>5*s.K[1] else 'B');ph=s.ph;s.Ap=np.c_[s.Ap,s.In] if s.mode=='A' or gaia else s.Ap;s.Av=np.c_[np.ones(len(ph)),np.sin(ph),np.cos(ph),np.sin(2*ph),np.cos(2*ph)][:, :(1 if s.mode=='B' and not gaia else 5 if s.nv>=14 else 3)];s.prep();s.plx=np.linalg.lstsq(s.Ap*s.wp[:,None],s.W[:,3]*s.wp,rcond=None)[0][2]
    def kin(s):
        # half-swing of the velocities at the pair's own period
        if len(s.V)<8:s.K=(0.,99.);return
        t,y,e=s.V[:,:3].T;ph=2*np.pi*t/s.PV;x=(t-1200)/1000;A=np.c_[np.ones(len(t)),x,x*x,np.sin(ph),np.cos(ph)];w=1/np.hypot(e,.5);C=np.linalg.pinv((A*w[:,None]).T@(A*w[:,None]));q=C@((A*w[:,None]).T@(y*w));r=(y-A@q)*w;C=C*max(1,r@r/max(1,len(t)-5));s.K=(float(np.hypot(q[3],q[4])),float(np.sqrt((C[3,3]+C[4,4])/2)))
    def prep(s):
        s.wt=1/np.hypot(s.T[:,2],s.jt);s.wv=1/np.hypot(s.V[:,2],s.jv);s.wp=1/np.hypot(s.W[:,4],s.jp)
        s.Q={}
        for n,A,w,y in(('t',s.At,s.wt,s.T[:,1]),('v',s.Av,s.wv,s.V[:,1]),('p',s.Ap,s.wp,s.W[:,3])):
            q=np.linalg.qr(A*w[:,None])[0] if len(w) else np.zeros((0,1));z=y*w;s.Q[n]=(q,z-q@(q.T@z))
    def pj(s,n,x):q=s.Q[n][0];return x-q@(q.T@x)
    def orb(s,t,p):P,e=np.exp(p[0]),p[1];E=kep(2*np.pi*(t-p[2])/P,e);return P,e,E,np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
    def cols(s,p):
        # amplitude unit: a_pair sin i in AU. delay = +z (away) of pair
        _,_,_,x,y=s.orb(s.T[:,0],p);ct=(x*np.sin(p[3])+y*np.cos(p[3]))*C_AU_S*s.wt
        if len(s.V):P,e,E,_,_=s.orb(s.V[:,0],p);d=1-e*np.cos(E);cv=(-np.sin(E)/d*np.sin(p[3])+np.sqrt(1-e*e)*np.cos(E)/d*np.cos(p[3]))*2*np.pi/P*KM*s.wv
        else:cv=np.zeros(0)
        return ct,cv
    def res(s,p,use):
        if s.mode=='B':return s.resB(p,use)
        ct,cv=s.cols(p);r=[];A,y=[],[]
        if 't' in use:A.append(s.pj('t',ct));y.append(s.Q['t'][1])
        if 'v' in use and len(cv):A.append(s.pj('v',cv));y.append(s.Q['v'][1])
        if A:A,y=np.concatenate(A),np.concatenate(y);a=A@y/(A@A+1e-30);r.append(y-a*A);s.a=a
        if 'p' in use:
            c=s.pcol(p);y=s.Q['p'][1];b=c@y/(c@c+1e-30)
            if ('t' in use or 'v' in use) and s.a*b<0:b=0.     # photocentre must follow the pair
            r.append(y-b*c);s.b=b
            if s.con and ('t' in use or 'v' in use):
                P=np.exp(p[0])/YR;ap=abs(s.a)/np.sin(p[5]);f=ap**3/P**2+1e-12;z=abs(s.b)/s.plx/(ap+1e-9)
                r.append(np.array([max(0,np.log((z+1e-9)/1.1))/.05,max(0,np.log(f/2.55))/.1,max(0,np.log(3e-5/f))/.1]))
        return np.concatenate(r)
    def pcol(s,p):
        _,_,_,x,yy=s.orb(s.W[:,0],p);u=x*np.cos(p[3])-yy*np.sin(p[3]);v=(x*np.sin(p[3])+yy*np.cos(p[3]))*np.cos(p[5]);O=p[4]
        return s.pj('p',((u*np.sin(O)+v*np.cos(O))*s.sn+(u*np.cos(O)-v*np.sin(O))*s.cs)*s.wp)
    def resB(s,p,use):
        """bright star = third star: moves opposite to the pair. s.a = pair a sin i, s.a3 = -third a sin i, s.b position size (sign as a3)"""
        ct,cv=s.cols(p);r=[];sg=0
        if 't' in use:A=s.pj('t',ct);y=s.Q['t'][1];s.a=A@y/(A@A+1e-30);r.append(y-s.a*A);sg=np.sign(s.a)
        s.a3=np.nan
        if 'v' in use and len(cv):
            A=s.pj('v',cv);y=s.Q['v'][1];q=A@y/(A@A+1e-30)
            if sg and q*sg>0:q=0.
            s.a3=q;r.append(y-q*A);sg=sg or -np.sign(q)
        if 'p' in use:
            c=s.pcol(p);y=s.Q['p'][1];b=c@y/(c@c+1e-30)
            if sg and b*sg>0:b=0.
            s.b=b;r.append(y-b*c)
        if s.con and use=='tvp':
            P=np.exp(p[0])/YR;si=np.sin(p[5]);ap=abs(s.a)/si;z=abs(s.b)/s.plx
            a3=abs(s.a3)/si if s.a3==s.a3 else z
            a3=a3+1e-6;ap=ap+1e-6;M=(ap+a3)**3/P**2;m3=M*ap/(ap+a3);mp=M-m3;lim=lambda x,lo,hi:max(0,np.log(lo/x),np.log(x/hi))
            r.append(np.array([max(0,np.log((z+1e-9)/a3/1.1))/.05,lim(m3,.3,5)/.1,lim(mp,.3,6)/.1]))
        return np.concatenate(r)
    con=True
    def grid(s,Ps,es=np.r_[0:.95:.08],nT=36):
        G=_c([(P,e,2000+k*P/nT) for P in Ps for e in es for k in range(nT)]);o=np.zeros((len(G),3));A=[]
        for n,t in(('t',s.T[:,0]),('v',s.V[:,0]),('p',s.W[:,0])):
            Q,z=s.Q[n];x=[_c(t),_c(getattr(s,'w'+n)),_c(z),_c(Q)];A+=[ctypes.c_int(len(z)),*map(_p,x[:3]),ctypes.c_int(Q.shape[1]),_p(x[3])];s.__dict__.setdefault('_k',[]).append(x)
        sn,cs=_c(s.sn),_c(s.cs);_l.grid(*A,_p(sn),_p(cs),ctypes.c_int(len(G)),_p(G),_p(o));s._k=[];return G,o
    def sep1(s,n,Ps=np.geomspace(500,40000,45)):
        """best separate orbit (free linear terms): chi2 and residuals"""
        G,o=s.grid(Ps);i='tvp'.index(n);best=1e99
        def f(p):
            t={'t':s.T,'v':s.V,'p':s.W}[n][:,0];w=getattr(s,'w'+n);P,e=np.exp(p[0]),p[1];E=kep(2*np.pi*(t-p[2])/P,e)
            if n=='v':d=1-e*np.cos(E);C=[-np.sin(E)/d,np.sqrt(1-e*e)*np.cos(E)/d]
            else:
                C=[np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)]
                if n=='p':C=[C[0]*s.sn,C[0]*s.cs,C[1]*s.sn,C[1]*s.cs]
            C=s.pj(n,(np.array(C)*w).T);q=np.linalg.lstsq(C,s.Q[n][1],rcond=None)[0];return s.Q[n][1]-C@q
        for k in np.argsort(o[:,i])[:400:40]:
            P,e,T=G[k];r=least_squares(f,[np.log(P),min(max(e,.01),.9),T],bounds=([6,0,-1e6],[11.5,.95,1e6]),x_scale=[.1,.1,.1*P],max_nfev=40)
            if 2*r.cost<best:best,b=2*r.cost,r
        return best,f(b.x)
    def fit(s,use,Ps,ntop=10,nf=60,lock=False):
        """constrained joint fit, started from the best points of the free grid"""
        G,o=s.grid(Ps);x2=sum(o[:,'tvp'.index(c)] for c in use);best=None;od=np.argsort(x2);st=[];
        for k in od:
            if all(abs(np.log(G[k,0]/G[q,0]))>.12 or abs(G[k,1]-G[q,1])>.15 or abs(((G[k,2]-G[q,2])/G[k,0]+.5)%1-.5)>.1 for q in st):st.append(k)
            if len(st)>=ntop:break
        for k in st:
            P,e,T=G[k];c=[]
            for w in np.arange(0,2*np.pi,np.pi/4):
                for O in np.arange(0,2*np.pi,np.pi/4):
                    for i in(.5,1.05,1.57,2.1,2.64):x=[np.log(P),min(max(e,.01),.9),T,w,O,i];c.append((np.sum(s.res(x,use)**2),x))
            c.sort(key=lambda a:a[0]);d=1e-4 if lock else 2.
            for _,x in c[:3]:
                r=least_squares(s.res,x,args=(use,),bounds=([x[0]-d,0,-1e6,-20,-20,0.02],[x[0]+d,.95,1e6,20,20,np.pi-.02]),x_scale=[.1,.1,.1*P,.3,.3,.3],max_nfev=nf)
                if best is None or r.cost<best.cost:best=r
        return best
    def scale(s):
        from scipy.optimize import brentq
        s.sep={}
        for n,A in(('t',s.At),('v',s.Av),('p',s.Ap)):
            m=len({'t':s.T,'v':s.V,'p':s.W}[n])
            if m<6:s.sep[n]=0.;continue
            for it in range(8):
                x2,r=s.sep1(n);dof=max(1,m-A.shape[1]-(5 if n!='p' else 7))
                if x2<=dof*1.03:break
                if n=='t':      # each eclipse type its own extra scatter
                    for q in(0,1):
                        m_=s.T[:,3]==q
                        if m_.sum()<4:continue
                        goal=m_.sum()*dof/m;raw=r[m_]*s.T[m_,2];f=lambda j:np.sum((raw/np.hypot(s.T[m_,2],j))**2)-goal
                        if f(0)<=0:continue
                        hi=1.
                        while f(hi)>0:hi*=2
                        s.T[m_,2]=np.hypot(s.T[m_,2],brentq(f,0,hi))
                    s.prep();continue
                e0={'t':s.T[:,2],'v':s.V[:,2],'p':s.W[:,4]}[n];j0=getattr(s,'j'+n);raw=r*np.hypot(e0,j0);f=lambda j:np.sum((raw/np.hypot(e0,j))**2)-dof;hi=1.
                while f(hi)>0:hi*=2
                setattr(s,'j'+n,max(brentq(f,0,hi),j0));s.prep()
            s.sep[n]=s.sep1(n)[0]
        g=lambda n:float(s.Q[n][1]@s.Q[n][1]-s.sep[n]) if len(s.Q[n][1]) else 0.
        s.tgain,s.vgain,s.pgain=g('t'),g('v'),g('p')
    def phys(s,p):
        s.res(p,'tvp');P=np.exp(p[0])/YR;si=np.sin(p[5]);ap=abs(s.a)/si;z=abs(s.b)/s.plx;d=dict(P=P,e=p[1],i=np.degrees(p[5]),ap=ap,plx=s.plx)
        if s.mode=='A':d.update(size=z/ap,m3=m3(ap**3/P**2,2.),mp=2.)
        else:a3=abs(s.a3)/si if s.a3==s.a3 else z;M=(ap+a3)**3/P**2;d.update(size=z/a3 if a3 else np.nan,a3=a3,m3=M*ap/(ap+a3),mp=M*a3/(ap+a3))
        return {k:float(v) for k,v in d.items()}
def m3(f,mp):
    from scipy.optimize import brentq
    return brentq(lambda m:m**3/(m+mp)**2-f,1e-9,1e12)
def run(tic,gaia=None,mode=None,Ps=np.geomspace(730,36525,60)):
    s=S(tic,gaia,mode);s.scale();b=s.fit('tvp',Ps);x=2*b.cost-sum(s.sep.values());return s,b,x
if __name__=='__main__':
    for tic in sys.argv[1:]:
        s,b,x=run(tic);q=s.phys(b.x);k=[np.sum(s.res(b.x,'tvp')[c]**2) for c in(slice(0,len(s.T)),slice(len(s.T),len(s.T)+len(s.V)),slice(len(s.T)+len(s.V),len(s.T)+len(s.V)+len(s.W)))]
        print(tic,'mode',s.mode,'pair swing in velocities %.1f+-%.1f'%s.K,'n',len(s.T),len(s.V),len(s.W),'v jit %.1f p jit %.2f'%(s.jv,s.jp),'gains t %.0f v %.0f p %.0f'%(s.tgain,s.vgain,s.pgain),'\n    EXCESS %.1f (t %.1f v %.1f p %.1f)'%(x,*[k[i]-s.sep[c] for i,c in enumerate('tvp')]),{k:round(v,2) for k,v in q.items()},flush=True)
        pickle.dump(dict(mode=s.mode,x=b.x,ex=x,q=q),open(f'po_{tic}.pkl','wb'))
