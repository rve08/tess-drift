"""times from ASAS-3 and Gaia, in pieces, after taking the present model off point by point"""
from fit import *
import csv,sys
sys.path.insert(0,D)
import dep2
from dep2 import Two,asas,SB
def light(k):
    o={};s=SB[k]
    try:
        a=asas(s)
        if a and a[4]>s['G']-.45: o['A']=(np.asarray(a[0],float),np.asarray(a[1],float))
    except Exception: pass
    fn=D+f'gaia/{k}.csv'
    if os.path.exists(fn):
        r=[x for x in csv.DictReader(open(fn)) if x['g_mag'] and x['g_obs_time']];o['G']=(np.array([float(x['g_obs_time']) for x in r])+2455197.5-2457000,np.array([float(x['g_mag']) for x in r]))
    fn=D+f'sn/{k}.csv'
    if os.path.exists(fn):
        R=[r for r in csv.DictReader(l for l in open(fn) if not l.startswith('#')) if r['quality']=='0' and r['detected']=='1' and r['mag']]
        for b in 'Vg':
            r=[x for x in R if x['band']==b]
            if len(r)>60:
                t=np.array([float(x['bjd']) for x in r])-2457000;m=np.array([float(x['mag']) for x in r]);c=np.array([x['camera'] for x in r])
                for v in set(c): m[c==v]-=np.median(m[c==v])
                o['S'+b]=(t,m)
    return {a:(t[np.isfinite(t+m)],(m-np.median(m))[np.isfinite(t+m)]) for a,(t,m) in o.items()}
_T={}
def tw(k):
    if k not in _T: x=Two(k);x.master();_T[k]=x
    return _T[k]
PIECE={'A':(350.,30.),'G':(400.,15.),'SV':(300.,20.),'Sg':(300.,20.)}
def pieces(k,P,y0,model,O,only=None):
    """model(t): predicted O-C in seconds against lap P (whole wave incl. start and lap). returns times (t, oc, err, 2, tag)"""
    T=tw(k);out=[]
    for tel,(t,m) in light(k).items():
        if only and tel not in only: continue
        W,fl=PIECE[tel];F=10**(-.4*m);oc=model(t)
        ph=((t-(oc+y0)/86400)/P)%1       # phase on the template's clock with the model taken off
        def shapes(d):    # d: extra lateness in days
            S=[]
            for i in(0,1):
                x=((ph-d/P-T.cen[i]+.5)%1-.5)/T.half[i];S.append(np.interp(x,T.x,T.E[i],left=0,right=0) if T.E[i] is not None else np.zeros(len(t)))
            return S
        H=[np.ones(len(t))]
        for h in(1,2): H+=[np.cos(tau*h*ph),np.sin(tau*h*ph)]
        d0=0.;w=np.ones(len(t));eps=.04*max(T.half)*P
        for it in range(8):
            S=shapes(d0);D1=[(a-b)/(2*eps) for a,b in zip(shapes(d0+eps),shapes(d0-eps))];X=np.array([-S[0],-S[1]]+H).T;c=np.linalg.lstsq(X*w[:,None],F*w,rcond=None)[0];r=F-X@c;sg=1.4826*np.median(abs(r-np.median(r)))+1e-6;w=1/np.sqrt(1+(r/sg/3)**2);g=-(c[0]*D1[0]+c[1]*D1[1]);gd=np.sum(w*w*g*r)/max(1e-12,np.sum(w*w*g*g));
            if it>1: d0+=np.clip(gd,-eps*3,eps*3)
        if c[0]<=0: continue
        i0,i1=np.sum((w*c[0]*D1[0])**2),np.sum((w*c[1]*D1[1])**2);W2[k]=float(.5*(i1-i0)/(i1+i0))
        # pieces: sideways shift of each about the common one
        S=shapes(d0);sg2=max(sg,1e-4);edges=np.arange(t.min(),t.max()+W,W);use=abs(g)>.05*abs(g).max()
        for a,b in zip(edges[:-1],edges[1:]):
            j=(t>=a)&(t<b)
            if (j&use).sum()<(4 if tel=='G' else 8): continue
            G_=np.sum((w*g)[j]**2);v=np.sum((w*w*g*r)[j])/G_;er=sg2/np.sqrt(G_)
            if er*86400>400: continue
            tt=np.sum(t[j]*(w*g)[j]**2)/G_
            out.append((float(tt),float((v+d0)*86400+model(np.array([tt]))[0]),float(np.hypot(er*86400,fl)),2,tel+str(int(2014.93+tt/365.25))))
    return out
