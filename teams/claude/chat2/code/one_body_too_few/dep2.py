"""second look: depth AND length of each eclipse in every sector, exposure length taken into account"""
from dep import *
from scipy.optimize import least_squares
YR=lambda t:2014.9335+(np.asarray(t))/365.25      # BTJD 0 = JD 2457000
def raw(f,ra,dec):
    h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']).astype(int)&~4096;c=1.;s=int(os.path.basename(f)[1:5])
    if 'QLP' not in f: c=float(h[1].header.get('CROWDSAP') or 1)
    elif s in BAD: t=true_time(s,np.array(d['CADENCENO']),ra,dec)
    k=np.isfinite(t+y)&(q==0)&(y>0);t,y=t[k],y[k]
    if len(t)<300: return None
    dt=np.median(np.diff(t));b=max(1,int(round(600/86400/dt)));m=len(t)//b*b;t=t[:m].reshape(-1,b).mean(1);y=y[:m].reshape(-1,b).mean(1);y=y/np.median(y)-(1-c);ok=y>0;return t[ok],-2.5*np.log10(y[ok]),c,max(dt*86400,b*dt*86400)
class Two:
    N=1500
    def __init__(s,key,P=None):
        s.s=SB[key];s.P=P or s.s['P'];s.d={}
        for f in sorted(glob.glob(D+f'lc/{key}/s0*.fits')):
            try: x=raw(f,s.s['ra'],s.s['dec'])
            except Exception: x=None
            if x: s.d[(int(os.path.basename(f)[1:5]),'Q' if 'QLP' in f else 'S')]=x
    def master(s):
        best=None
        for k,(t,m,c,te) in s.d.items():
            q=(1 if k[1]=='S' else .1)*(1 if te<700 else .15)*min(1,np.ptp(t)/20)
            if best is None or q>best[0]: best=(q,k)
        s.ref=best[1];t,m,c,te=s.d[s.ref];P=s.P;n=400;r=flat(t,m,np.ones(len(t),bool),P)
        # refine the beat inside the sector
        for it in range(3):
            j=np.isfinite(r);bb=(9e9,P)
            for p in P*(1+np.linspace(-1,1,41)*P/np.ptp(t)*.03/3**it) if it else [P]:
                b,_=bins(t[j]/p,r[j],n);z=np.sum((r[j]-np.interp((t[j]/p%1)*n,np.arange(n)+.5,b,period=n))**2)
                if z<bb[0]: bb=(z,p)
            P=bb[1];b,_=bins(t[j]/P,r[j],n);base,w1,w2=windows(b,n);mask=np.ones(len(t),bool);i=((t/P)%1*n).astype(int)%n
            for p,a,bb_,d in(w1,w2): mask&=~(((i-p+a)%n)<=a+bb_)
            r=flat(t,m,mask,P)
        s.Pr=P;s.pos=[(w1[0]+.5)/n,(w2[0]+.5)/n];s.half=[(w1[1]+w1[2]+2)/2/n,(w2[1]+w2[2]+2)/2/n];s.cen=[((w1[0]+.5)+(w1[2]-w1[1])/2)/n,((w2[0]+.5)+(w2[2]-w2[1])/2)/n]
        r=1-10**(-.4*r)      # share of the light lost: other light in the pixels only scales this, in magnitudes it would also change the shape
        s.E=[];x=np.linspace(-1.3,1.3,261)
        for c0,h in zip(s.cen,s.half):
            ph=((t/P-c0+.5)%1-.5)/h;j=np.isfinite(r)&(abs(ph)<1.6);o=j&(abs(ph)>1.05)
            if o.sum()<6 or j.sum()<20: s.E.append(None);continue
            l=np.polyfit(ph[o],r[o],1);y=r[j]-np.polyval(l,ph[j]);e=np.array([np.median(y[abs(ph[j]-v)<max(.02,.35*600/86400/P/h)]) if np.sum(abs(ph[j]-v)<max(.02,.35*600/86400/P/h))>=2 else np.nan for v in x]);k=np.isfinite(e);e=np.interp(x,x[k],e[k]);e=np.convolve(np.r_[e[:2],e,e[-2:]],np.ones(5)/5,'valid');e=np.where(abs(x)>1.05,0,np.clip(e,0,None));s.E.append(e)
        s.x=x;s.dep=[e.max() if e is not None else 0 for e in s.E];s.te0=te
    def shape(s,i,ph,w,te):
        """eclipse i, ph in half widths from its middle; smeared over the exposure"""
        g=np.linspace(-2.2,2.2,881);e=np.interp(g/w,s.x,s.E[i],left=0,right=0);L=np.sqrt(max(0,te**2-s.te0**2))/86400/s.P/s.half[i];n=int(round(L/(g[1]-g[0])))
        if n>1: e=np.convolve(np.pad(e,n),np.ones(n)/n,'same')[n:-n]
        return np.interp(ph,g,e,left=0,right=0)
    def one(s,t,m,te,i,P,sh0,wfree=True,rng=.6):
        """data near eclipse i with its own shift; returns depth factor, width factor"""
        ph0=((t/P-s.cen[i]-sh0*s.half[i]+.5)%1-.5)/s.half[i];cyc=np.floor(t/P-s.cen[i]-sh0*s.half[i]+.5)
        def fit(p,full=False):
            sh,w=p[0],np.exp(p[1]) if wfree else 1.;ph=ph0-sh;j=abs(ph)<1.7;x=ph[j];S=s.shape(i,x,w,te);_,u=np.unique(cyc[j],return_inverse=True);nu=u.max()+1;cn=np.bincount(u)
            dm=lambda v:v-(np.bincount(u,v)/cn)[u]
            S_,x_,y_=dm(S),dm(x),dm(m[j]);a11,a12,a22=S_@S_,S_@x_,x_@x_;b1,b2=S_@y_,x_@y_;D_=a11*a22-a12*a12
            if not D_>0: r=y_;c=(0.,0.)
            else: c=((a22*b1-a12*b2)/D_,(a11*b2-a12*b1)/D_);r=y_-c[0]*S_-c[1]*x_
            return (c[0],r,np.c_[S_,x_],j.sum(),(abs(x)<.8).sum(),nu) if full else r
        def cost(p): r=fit(p);sg=1.4826*np.median(abs(r))+1e-5;return np.sum(np.log(1+(r/sg/3)**2))*0+np.sum(np.minimum(r**2,(5*sg)**2))/len(r)
        best=None
        for a in np.linspace(-rng,rng,25):
            for lw in(np.log([.85,1,1.15]) if wfree else [0.]):
                q=cost((a,lw))
                if best is None or q<best[0]: best=(q,a,lw)
        from scipy.optimize import minimize
        z=minimize(cost,best[1:],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-12,initial_simplex=np.array([[best[1],best[2]],[best[1]+.03,best[2]],[best[1],best[2]+.03]])));p=z.x;c,r,X,n,ne,nc=fit(p,True)
        # errors: numerical derivatives
        h=1e-3;f0=np.r_[r];J=np.c_[-X,(fit((p[0]+h,p[1]))[:len(r)]-r)/h if len(fit((p[0]+h,p[1])))==len(r) else r*0]
        if wfree: v=fit((p[0],p[1]+h));J=np.c_[J,(v-r)/h if len(v)==len(r) else r*0]
        sg=1.4826*np.median(abs(r));
        ph_=ph0-p[0];ph_=ph_[abs(ph_)<1.7];g_=(s.shape(i,ph_+.02,1.,te)-s.shape(i,ph_-.02,1.,te))/.04;esh_=sg/max(1e-9,abs(c)*np.sqrt(np.sum(g_**2)))
        try: Cv=np.linalg.pinv(J.T@J)*sg**2*len(r)/max(1,len(r)-J.shape[1])
        except Exception: Cv=np.eye(J.shape[1])
        return dict(s=float(c),es=float(np.sqrt(Cv[0,0])),lw=float(p[1]) if wfree else 0.,elw=float(np.sqrt(Cv[-1,-1])) if wfree else 0.,sh=float(p[0]+sh0),esh=float(esh_),sg=float(sg),n=int(n),ne=int(ne),nc=int(nc))
def study(key,asas3=True):
    s=Two(key);s.master();o=dict(key=key,P=s.P,Pr=s.Pr,ref=f'{s.ref[0]}{s.ref[1]}',dep=s.dep,half_h=[h*s.P*24 for h in s.half],cen=s.cen,rows=[])
    t0=np.median(s.d[s.ref][0]);P=s.P
    for k,(t,m,c,te) in s.d.items():
        # slow drift out
        ph=(t/P)%1;sh=0
        A=[None,None];b,_=bins(t/P,flat(t,m,np.ones(len(t),bool),P)[...],200)
        # rough shift from the folded curve against the master
        mm=np.zeros(200);xx=(np.arange(200)+.5)/200
        for c0,h,E in zip(s.cen,s.half,s.E):
            if E is not None: mm+=np.interp(((xx-c0+.5)%1-.5)/h,s.x,E,left=0,right=0)
        if b is None: continue
        cc=[np.sum((b-b.mean())*np.roll(mm-mm.mean(),j)) for j in range(200)];j0=int(np.argmax(cc))/200
        r=dict(sector=k[0],src=k[1],yr=float(YR(np.median(t))),crowd=round(c,3),te=round(te))
        g=segs(t);mk=np.ones(len(t),bool)
        for c0,h in zip(s.cen,s.half): mk&=abs((t/P-j0-c0+.5)%1-.5)>1.2*h
        m2=1-10**(-.4*flat(t,m,mk,P));ok=np.isfinite(m2)
        for i in(0,1):
            if s.E[i] is None: continue
            try: r[f'e{i+1}']=s.one(t[ok],m2[ok],te,i,P,j0/s.half[i],False,.5);h_=s.half[i];q_=r[f'e{i+1}'];pp=((t[ok]/P-s.cen[i]-q_['sh']*h_+.5)%1-.5);w_=abs(pp)<h_;q_['t']=float(t[ok][w_].mean()) if w_.any() else float('nan');q_['oc']=q_['sh']*h_*P*86400;q_['eoc']=q_['esh']*h_*P*86400
            except Exception as e: r[f'x{i+1}']=repr(e)[:80]
        o['rows'].append(r)
    if asas3:
        a=asas(s.s)
        if a:
            t,m,fl,sc,V=a;z=json.load(open(D+'depA.json')).get(key,{}).get('a3') or json.load(open(D+'depB.json')).get(key,{}).get('a3')
            o['V']=float(V)
    return o
