"""depth of both eclipses: one master shape per star from TESS, laid on every TESS sector and on ASAS-3"""
import json,os,glob,numpy as np,warnings
warnings.filterwarnings('ignore')
from astropy.io import fits
import sys;sys.path.insert(0,"/mnt/user-data/uploads/tess-drift/teams/claude/chat4/qlp_clock")
from qlp_time import true_time
BAD=(14,15,80,85,99,100,101,102,103,104)
D='/home/claude/rv/dep/';ST=json.load(open(D+'stars.json'));SB={s['key']:s for s in ST}
def asas(s,rad=30):
    f=D+f"a3/{s['key']}.txt";R=[];use=False;ds='';ra0=0
    for l in open(f):
        if l.startswith('#dataset'): ds=l.split(';')[1].split()[1] if ';' in l else l;use=False
        elif l.startswith('#ra='): ra0=float(l.split()[1])*15
        elif l.startswith('#dec='): de0=float(l.split()[1]);use=3600*np.hypot((ra0-s['ra'])*np.cos(np.radians(s['dec'])),de0-s['dec'])<rad
        elif l[0]!='#' and use:
            w=l.split()
            if len(w)>=13 and w[11] in 'AB': R.append((float(w[0])+2450000,ds,*map(float,w[1:6])))
    if len(R)<60: return None
    t=np.array([r[0] for r in R]);fl=np.array([r[1] for r in R]);m=np.array([r[2:] for r in R]);best=None
    for ap in range(5):
        x=m[:,ap].copy();x[x>29]=np.nan
        for f_ in np.unique(fl):
            i=fl==f_
            if i.sum()>=20: x[i]-=np.nanpercentile(x[i],35)
            else: x[i]=np.nan
        # scatter from neighbours in brightness: spread of the bright half
        sc=1.4826*np.nanmedian(abs(x[x<0])) if np.sum(x<0)>20 else 9
        if best is None or sc<best[0]: best=(sc,ap,x)
    k=np.isfinite(best[2])&(abs(best[2])<4);V=np.nanpercentile(m[:,best[1]][m[:,best[1]]<29],35);return t[k]-2457000+79/86400,best[2][k],fl[k],best[0]*1.5,V
def sector(f,P,ra=None,dec=None):
    """BTJD, magnitudes with the slow drift taken off; raw light, SPOC corrected for neighbours with its own number"""
    h=fits.open(f);d=h[1].data;n=d.names;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']).astype(int)&~4096;c=1.
    if 'QLP' not in f: c=float(h[1].header.get('CROWDSAP') or 1)
    if 'QLP' in f and int(os.path.basename(f)[1:5]) in BAD: t=true_time(int(os.path.basename(f)[1:5]),np.array(d['CADENCENO']),ra,dec)
    k=np.isfinite(t+y)&(q==0)&(y>0);t,y=t[k],y[k]
    if len(t)<300: return None
    y=y/np.median(y);y=y-(1-c)
    dt=np.median(np.diff(t));b=max(1,int(round(600/86400/dt)));m=len(t)//b*b;t=t[:m].reshape(-1,b);y=np.median(y[:m].reshape(-1,b),1);t=t.mean(1);ok=y>0;return t[ok],-2.5*np.log10(y[ok]),c
def segs(t,gap=.7): return np.r_[0,np.cumsum(np.diff(t)>gap)]
def flat(t,m,mask,P):
    """take off a slow curve per piece of the sector, fitted outside the eclipses"""
    r=m.copy();g=segs(t)
    for i in np.unique(g):
        j=g==i;o=j&mask
        if o.sum()<20: r[j]=np.nan;continue
        L=np.ptp(t[j]);deg=min(3,int(L//max(3.,1.*P)));x=(t-t[j].mean())/max(L,1);w=np.ones(o.sum())
        for _ in range(4): c=np.polyfit(x[o],m[o],deg,w=w);z=m[o]-np.polyval(c,x[o]);s_=max(1e-4,1.4826*np.median(abs(z)));w=1/np.sqrt(1+(z/s_/2)**2)
        r[j]=m[j]-np.polyval(c,x[j])
    return r
def bins(ph,m,n):
    i=np.minimum((ph%1*n).astype(int),n-1);o=np.full(n,np.nan)
    for k in np.unique(i): o[k]=np.median(m[i==k])
    k=np.isfinite(o);return np.interp(np.arange(n),np.arange(n)[k],o[k],period=n) if k.sum()>n*.3 else None,k.mean()
def windows(c,n):
    base=np.median(np.sort(c)[:n//2]);p=int(np.argmax(c));d=c[p]-base;out=[]
    def grow(p,d):
        a=b=0
        while a<n//4 and c[(p-a)%n]-base>.12*d: a+=1
        while b<n//4 and c[(p+b)%n]-base>.12*d: b+=1
        return a,b
    a,b=grow(p,d);w1=(p,int(a*1.15)+1,int(b*1.15)+1,d);free=np.ones(n,bool);free[(np.arange(p-int(1.4*a)-2,p+int(1.4*b)+3))%n]=False
    x=np.where(free,c,-9);p2=int(np.argmax(np.convolve(np.r_[x[-2:],x,x[:2]],np.ones(5)/5,'valid')));d2=np.median(c[(np.arange(p2-1,p2+2))%n])-base;a,b=grow(p2,d2) if d2>0 else (0,0);return base,w1,(p2,int(a*1.15)+1,int(b*1.15)+1,d2)
class Star_:
    N=400
    def __init__(s,key):
        s.s=SB[key];s.P=s.s['P'];s.sec={};s.src={}
        for f in sorted(glob.glob(D+f'lc/{key}/s*.fits')):
            try: x=sector(f,s.P,s.s['ra'],s.s['dec'])
            except Exception: x=None
            if x: s.sec[int(os.path.basename(f)[1:5])]=x;s.src[int(os.path.basename(f)[1:5])]='QLP' if 'QLP' in f else 'SPOC'
    def master(s,P=None):
        """phase from the deepest point; built from all sectors, each with its own shift"""
        P=P or s.P;n=s.N;best=None
        for k,(t,m,c) in s.sec.items():
            r=flat(t,m,np.ones(len(t),bool),P);j=np.isfinite(r);b,cov=bins(t[j]/P,r[j],n)
            if b is None: continue
            for _ in range(2):
                base,w1,w2=windows(b,n);mask=np.ones(len(t),bool);i=((t/P)%1*n).astype(int)%n
                for p,a,bb,d in(w1,w2): mask&=~(((i-p+a)%n)<=a+bb)
                r=flat(t,m,mask,P);j=np.isfinite(r);b2,cov=bins(t[j]/P,r[j],n)
                if b2 is not None: b=b2
            q=cov*len(t)*(.2 if s.src[k]=='QLP' else 1)
            if best is None or q>best[0]: best=(q,k,b)
        if best is None: return False
        s.ref,b=best[1],best[2];base,w1,w2=windows(b,n);b=np.roll(b,-w1[0]);base,w1,w2=windows(b,n);s.w=(w1,w2);s.base=base;x=np.arange(n);E=[]
        for p,a,bb,d in(w1,w2):
            i=(np.arange(p-a,p+bb+1))%n;e=np.zeros(n);line=np.interp(np.arange(len(i)),[0,len(i)-1],[b[i[0]],b[i[-1]]]);e[i]=np.clip(b[i]-line,0,None);E.append(e)
        o=b-E[0]-E[1]-base;F=np.fft.rfft(o);F[7:]=0;o=np.fft.irfft(F,n);s.E1,s.E2,s.O=E[0],E[1],o;s.d=(E[0].max(),E[1].max());return True
    def design(s,ph,d2=0.):
        n=s.N;x=(ph%1)*n;f=lambda a,x:np.interp(x,np.arange(n+1),np.r_[a,a[0]]);return np.c_[np.ones(len(ph)),f(s.E1,x),f(s.E2,(x-d2*n)%n),f(s.O,x)]
    def lay(s,t,m,g_,sig,P,f0s,shifts,d2s=(0.,),useO=True):
        """best shift; robust; returns s1,s2,errors. g_: level per field"""
        cs=np.unique(g_);Z=(g_[:,None]==cs)*1.;best=None
        def fit(f,sh,d2,w):
            A=s.design(t*f-sh,d2);X=np.c_[Z,A[:,1:4] if useO else A[:,1:3]];M=(X*w[:,None]).T@X+1e-9*np.eye(X.shape[1])*len(t);c=np.linalg.solve(M,(X*w[:,None]).T@m);r=m-X@c;return c,r,M
        w=np.ones(len(t))/sig**2
        for f in f0s:
            for sh in shifts:
                c,r,_=fit(f,sh,0.,w);q=np.sum(np.minimum((r/sig)**2,16))
                if best is None or q<best[0]: best=(q,f,sh,0.)
        for it in range(3):
            q,f,sh,d2=best;c,r,_=fit(f,sh,d2,w);sg=max(.3*sig,1.4826*np.median(abs(r)));w=1/sg**2/(1+(r/sg/3)**2);best=(1e99,f,sh,d2);st=.5**it
            for a in np.linspace(-1,1,9)*(f0s[1]-f0s[0] if len(f0s)>1 else 0)*st if len(f0s)>1 else [0.]:
                for b in np.linspace(-1,1,9)*(shifts[1]-shifts[0])*st:
                    for e in d2s:
                        c,r,_=fit(f+a,sh+b-a*0,e if it==2 or len(d2s)==1 else d2,w);q=np.sum(w*r*r)
                        if q<best[0]: best=(q,f+a,sh+b,e if it==2 or len(d2s)==1 else d2)
        q,f,sh,d2=best;c,r,M=fit(f,sh,d2,w);C=np.linalg.inv(M);k=len(cs);nn=len(t);x2=np.sum(w*r*r)/max(1,nn-len(c)-3);e=np.sqrt(np.diag(C)*max(1,x2));A=s.design(t*f-sh,d2);n1,n2=int(np.sum(A[:,1]>.3*s.d[0])),int(np.sum(A[:,2]>.3*s.d[1])) if s.d[1]>0 else 0
        return dict(s1=float(c[k]),e1=float(e[k]),s2=float(c[k+1]),e2=float(e[k+1]),s0=float(c[k+2]) if useO else 0.,f=float(f),sh=float(sh%1),d2=float(d2),sg=float(1.4826*np.median(abs(r))),n=nn,n1=n1,n2=n2)
def go(key):
    s=Star_(key);o=dict(key=key,part=s.s['part'],sectors=sorted(s.sec),src=s.src)
    try:
        if not s.sec or not s.master(): o['fail']='no TESS shape';return o
        P=s.P;o.update(ref=s.ref,d1=float(s.d[0]),d2=float(s.d[1]),w1=float((s.w[0][1]+s.w[0][2])/s.N*P*24),w2=float((s.w[1][1]+s.w[1][2])/s.N*P*24),ph2=float(s.w[1][0]/s.N),tess={},crowd={k:v[2] for k,v in s.sec.items()})
        for k,(t,m,c) in s.sec.items():
            sh=np.arange(0,1,1/200)
            # which points are outside: first lay without mask, then again
            r=flat(t,m,np.ones(len(t),bool),P);j=np.isfinite(r);z=s.lay(t[j],r[j],np.zeros(j.sum()),.01,P,[1/P],sh);A=s.design(t/P-z['sh']);mask=(A[:,1]<.02*max(s.d[0],1e-6))&(A[:,2]<.02*max(s.d[1],1e-6));r=flat(t,m,mask,P);j=np.isfinite(r)
            if j.sum()<100: continue
            o['tess'][k]=s.lay(t[j],r[j],np.zeros(j.sum()),.005,P,[1/P],z['sh']+np.arange(-6,7)/s.N/2)
        a=asas(s.s) if os.path.exists(D+f'a3/{key}.txt') else None
        if a is None: o['a3fail']='no ASAS light';return o
        t,m,fl,sc,V=a;T=np.ptp(t);o['V']=float(V);f0=1/P+np.arange(-3,3.01,.12)/T
        z=s.lay(t,m,fl,max(.02,sc),P,f0,np.arange(0,1,1/160),d2s=(0.,));z=s.lay(t,m,fl,max(.02,sc),P,[z['f']],z['sh']+np.arange(-4,5)/800,d2s=np.arange(-8,9)/800);o['a3']=z
        md=np.median(t);o['a3h']=[]
        for h in(t<md,t>=md):
            y=s.lay(t[h],m[h],fl[h],max(.02,sc),P,[z['f']],z['sh']+np.arange(-6,7)/800,d2s=(z['d2'],));o['a3h'].append(y)
    except Exception as e:
        import traceback;o['fail']=traceback.format_exc()[-400:]
    return o
