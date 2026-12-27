# Physical eclipse fit: two limb-darkened discs on a fixed relative orbit. Common stars and orbit for all years; only the tilt (or only the third light, or only the
# direction of the ellipse) may differ from season to season. Which single change explains depth AND duration of BOTH eclipses?
import sys,os,ctypes,pickle,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'code')
from common import *
from scipy.optimize import least_squares
_L=ctypes.CDLL('/root/work/code/ecl.so');_dp=np.ctypeslib.ndpointer(np.float64,flags='C');_L.blocked.argtypes=[ctypes.c_int,_dp,ctypes.c_double,ctypes.c_double,ctypes.c_double,_dp]
_C={}
def blocked(z,k,u1,u2):
    key=(float(k),float(u1),float(u2));r=_C.get(key)
    if r is None:
        g=(1+k)*np.sin(np.linspace(0,1,260)*np.pi/2);o=np.zeros(260);_L.blocked(260,np.ascontiguousarray(g),*key,o)
        if len(_C)>400:_C.clear()
        r=_C[key]=(g,o)
    return np.interp(np.abs(z),r[0],r[1],right=0.)
def ph(t,T0,P):return (t-T0+P/2)%P-P/2
CK=pickle.load(open('data/clocks.pkl','rb'))
def seasons(tic,edges=None,nb=70,only=None):
    """season-folded, binned eclipses; each sector shifted by its own measured delay; each eclipse divided by a straight line through the light next to it"""
    o=CK[tic];T,hw,cs=o['x'];hw=hw/24;ck=o['ck'];S=sorted({s for ty in ck for s in ck[ty][2]});tm={s:None for s in S};O=[]
    G={}
    for s in S:
        g=[(1,13),(14,26),(27,39),(40,55),(56,69),(70,86),(87,99),(100,120)];G[s]=next(i for i,(a,b) in enumerate(g) if a<=s<=b)
    for gi in sorted(set(G.values())):
        for ty in 'ps':
            if ty not in ck:continue
            T0,P,oc,er=ck[ty];W=1.9*hw;X=[];Y=[];tt=[]
            for s in S:
                if G[s]!=gi or s not in oc or (only and s not in only):continue
                fn=f'lc4/{tic}_{s}.npz'
                if not os.path.exists(fn):continue
                z=np.load(fn);t=z['t'];F=z['sap'].astype(float);ok=np.isfinite(F)&(F>0);F=F/np.nanmedian(F[ok]);x=ph(t,T0+oc[s]/86400,P);kk=np.round((t-T0)/P).astype(int);q=(np.abs(x)<W)&ok;out=np.abs(x)>1.25*hw
                for c in np.unique(kk[q]):
                    i=q&(kk==c);j=i&out
                    if (x[j]<0).sum()<8 or (x[j]>0).sum()<8 or i.sum()<.8*2*W*720:continue
                    b=np.polyfit(x[j],F[j],1);X.append(x[i]);Y.append(1-F[i]/np.polyval(b,x[i]));tt.append(np.median(t[i]))
            if not X:continue
            X=np.concatenate(X);Y=np.concatenate(Y);ed=np.linspace(-1.25*hw,1.25*hw,nb+1);i=np.digitize(X,ed)-1;ce=(ed[1:]+ed[:-1])/2;m=[];e=[];xx=[]
            for b in range(nb):
                y=Y[i==b]
                if len(y)<5:continue
                md=np.median(y);sd=1.4826*np.median(np.abs(y-md))+1e-7;g=np.abs(y-md)<5*sd;m.append(y[g].mean());e.append(max(sd/np.sqrt(g.sum()),1e-6));xx.append(X[i==b][g].mean())
            O.append(dict(season=gi,ty=ty,x=np.array(xx),y=np.array(m),e=np.array(e),t=float(np.mean(tt)),n=len(tt)))
    dphi=((ck['s'][0]-ck['p'][0])/ck['p'][1])%1 if 's' in ck else .5
    return O,ck['p'][1],dphi,hw
def kep(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi;E=M+e*np.sin(M)
    for _ in range(12):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
class Fit:
    def __init__(s,tic,**k):
        s.O,s.P,s.dphi,s.hw=seasons(tic,**k);s.tic=tic;s.S=sorted({o['season'] for o in s.O});s.ts={q:np.mean([o['t'] for o in s.O if o['season']==q]) for q in s.S};s.k=5e-4;s.ec=None
    def model(s,x,ty,p):
        r1,k,J,u1,u2,f3,h,ci=p['r1'],p['k'],p['J'],p['u1'],p['u2'],p['f3'],p['h'],p['ci'];ec=p['ec'];e=np.hypot(ec,h);w=np.arctan2(h,ec) if e>0 else 0.
        f1=(1-f3)/(1+J*k*k*(1-u2/3)/(1-u1/3));f2=1-f3-f1;si=np.sqrt(1-ci*ci)
        nu0=(np.pi/2-w) if ty=='p' else (-np.pi/2-w)                           # conjunctions
        E0=2*np.arctan2(np.sqrt(1-e)*np.sin(nu0/2),np.sqrt(1+e)*np.cos(nu0/2));M0=E0-e*np.sin(E0);E=kep(M0+2*np.pi*x/s.P,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));d=(1-e*np.cos(E))*np.sqrt(np.maximum(1-(si*np.sin(nu+w))**2,0))
        return f1*blocked(d/r1,k,u1,0.) if ty=='p' else f2*blocked(d/(r1*k),1/k,u2,0.)
    def names(s,mode):
        c=['r1','k','J','u1','u2','f3','h','ci']+['dp','ds'];v=dict(tilt='ci',light='f3',turn='h',J='J',none=None,size='r1')[mode];return c,v
    def unpack(s,q,mode,q0):
        c,v=s.names(mode);p=dict(zip(c,q[:len(c)]));dv=dict(zip(s.S[1:],q[len(c):])) if v else {};return p,v,{s.S[0]:0.,**dv}
    def res(s,q,mode,full=False):
        p,v,dv=s.unpack(q,mode,None);R=[];Mo=[]
        # e cos w from the measured phase of the secondary, corrected for e sin w (iterate the exact relation)
        for o in s.O:
            pp=dict(p);
            if v:pp[v]=p[v]+dv[o['season']]
            pp['ec']=s.ecosw(pp['h'],pp['ci']);m=s.model(o['x']-p['dp' if o['ty']=='p' else 'ds'],o['ty'],pp)
            lo=np.abs(o['x'])>1.13*s.hw;b=np.polyfit(o['x'][lo],o['y'][lo]-m[lo],1) if lo.sum()>4 else [0,0];m=m+0*np.polyval(b,o['x'])
            R.append((o['y']-m)/np.hypot(o['e'],s.k*max(o['y'].max(),1e-4)*.2+2e-6));Mo.append(m)
        r=np.concatenate(R)
        pri=[(p['u1']-.32)/.12,(p['u2']-.35)/.12,(min(p['f3'],0))/1e-3,p['f3']/.4]
        return (Mo,R) if full else np.r_[r,pri]
    def ecosw(s,h,ci):
        lo,hi=-.7,.7
        def dph(ec):
            e=np.hypot(ec,h);w=np.arctan2(h,ec)
            def M(nu):E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2));return E-e*np.sin(E)
            return ((M(-np.pi/2-w)-M(np.pi/2-w))/(2*np.pi))%1
        for _ in range(34):
            m=(lo+hi)/2
            if dph(m)<s.dphi:lo=m
            else:hi=m
        return (lo+hi)/2
    def fit(s,mode,q0=None,verbose=False):
        c,v=s.names(mode);nS=len(s.S)-1 if v else 0;best=None
        yp=max(o['y'].max() for o in s.O if o['ty']=='p');ys=max([o['y'].max() for o in s.O if o['ty']=='s']+[1e-4]);wd=np.pi*2*s.hw/s.P
        st=[]
        if q0 is not None:st=[np.r_[q0[:len(c)],np.zeros(nS)]]
        else:
            for b in(.1,.5,.8):
                for k in(.45,.8,1.2):
                    rs=wd/np.sqrt(1-b*b);st.append(np.r_[[rs/(1+k),k,min(ys/yp,1.5),.32,.35,.02,0.,b*rs,0,0],np.zeros(nS)])
        lo=np.r_[[.003,.08,1e-3,0,0,-.05,-.6,0,-.05,-.05],np.full(nS,-.3)];hi=np.r_[[.5,8,8,.9,.9,.95,.6,.5,.05,.05],np.full(nS,.3)];xs=np.r_[[.01,.1,.1,.1,.1,.05,.02,.01,1e-3,1e-3],np.full(nS,.002)]
        T=[]
        for q in st:
            try:T.append(least_squares(s.res,np.clip(q,lo+1e-6,hi-1e-6),args=(mode,),bounds=(lo,hi),x_scale=xs,max_nfev=14 if q0 is None else 60))
            except Exception as x:continue
        T.sort(key=lambda r:r.cost)
        for r in T[:2 if q0 is None else 1]:
            r=least_squares(s.res,r.x,args=(mode,),bounds=(lo,hi),x_scale=xs,max_nfev=80)
            if best is None or r.cost<best.cost:best=r
        n=len(best.fun)-4;J=best.jac;cov=np.linalg.pinv(J.T@J);return dict(x=best.x,chi=2*best.cost,n=n,k=len(best.x),cov=cov)

    def persector(s,b):
        """tilt change (deg) in every sector from shape and duration only: free depth, shift and sloping baseline for each eclipse type"""
        p,v,dv=s.unpack(b['x'],'none',None);p['ec']=s.ecosw(p['h'],p['ci']);o=CK[s.tic];T,hw,cs=o['x'];hw=hw/24;ck=o['ck'];R=[];d=1e-4
        for ty in 'ps':
            if ty not in ck:continue
            T0,P,oc,er=ck[ty];W=1.9*hw;g=np.linspace(-W,W,401);dt=p['dp' if ty=='p' else 'ds'];m0=s.model(g-dt,ty,p);q=dict(p);q['ci']=p['ci']-d;mi=(s.model(g-dt,ty,q)-m0)/d*np.pi/180*np.sqrt(1-p['ci']**2);dm=np.gradient(m0,g)
            for sec in sorted(oc):
                fn=f'lc4/{s.tic}_{sec}.npz'
                if not os.path.exists(fn):continue
                z=np.load(fn);t=z['t'];F=z['sap'].astype(float);ok=np.isfinite(F)&(F>0);F=F/np.nanmedian(F[ok]);x=ph(t,T0+oc[sec]/86400,P);kk=np.round((t-T0)/P).astype(int);qq=(np.abs(x)<W)&ok;out=np.abs(x)>1.25*hw;X=[];Y=[];K=[]
                for c in np.unique(kk[qq]):
                    i=qq&(kk==c);j=i&out
                    if (x[j]<0).sum()<8 or (x[j]>0).sum()<8 or i.sum()<.8*2*W*720:continue
                    bb=np.polyfit(x[j],F[j],1);X.append(x[i]);Y.append(1-F[i]/np.polyval(bb,x[i]));K.append(np.full(i.sum(),c))
                if not X:continue
                X=np.concatenate(X);Y=np.concatenate(Y);K=np.concatenate(K);A=np.c_[np.ones(len(X)),X,np.interp(X,g,m0),np.interp(X,g,dm),np.interp(X,g,mi)]
                sc=np.sqrt((A*A).sum(0))+1e-30;A=A/sc;w=np.ones(len(X))
                for _ in range(3):
                    H=(A*w[:,None]).T@A+1e-9*np.eye(5);c=np.linalg.solve(H,(A*w[:,None]).T@Y);r=Y-A@c;sd=1.4826*np.median(np.abs(r))+1e-9;w=(np.abs(r)<5*sd).astype(float)
                Hi=np.linalg.inv(H);V=Hi*(w*r*r).sum()/max(w.sum()-5,1);B=np.zeros((5,5));C=np.unique(K)
                for k in C:v_=A[K==k].T@(w*r)[K==k];B+=np.outer(v_,v_)
                Vc=Hi@B@Hi*(len(C)/max(len(C)-1,1));e=np.sqrt(max(V[4,4],Vc[4,4] if len(C)>=3 else 0));R.append((ty,sec,float(np.median(t)),float(c[4]/sc[4]/c[2]*sc[2]),float(e/sc[4]/abs(c[2])*sc[2]),float(c[2]/sc[2]),len(C)))
        return R
