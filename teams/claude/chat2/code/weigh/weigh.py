# One fit: Gaia speeds + Gaia positions + TESS eclipse shapes. Star 1 = the star whose speed Gaia measures.
exec(open('/home/claude/rv/we/orb.py').read());import glob
from astropy.io import fits
GX,GW=np.polynomial.legendre.leggauss(48)
def cover(d,R,r,u1,u2):   # share of the light of a disc of radius R (limb darkened) hidden by a dark disc of radius r at distance d
    out=np.zeros(len(d));k=np.where(d<R+r)[0]
    if len(k)==0: return out
    dd=np.maximum(d[k],1e-9);lo=np.maximum(0,dd-r);hi=np.minimum(R,dd+r);lo=np.where(r>dd,0,lo);x=(hi+lo)[:,None]/2+(hi-lo)[:,None]/2*GX;w=(hi-lo)[:,None]/2*GW
    mu=np.sqrt(np.clip(1-(x/R)**2,0,1));I=1-u1*(1-mu)-u2*(1-mu)**2;c=(x*x+dd[:,None]**2-r*r)/(2*np.maximum(x,1e-12)*dd[:,None]);th=np.arccos(np.clip(c,-1,1));out[k]=(2*th*x*I*w).sum(1)/(np.pi*R*R*(1-u1/3-u2/6));return out
def sky(t,P,e,w,tp,inc):   # distance on the sky in units of a, and which star is behind (+1: star 1)
    f,_=kf(t,P,e,tp);rr=(1-e*e)/(1+e*np.cos(f));s=np.sin(f+w);return rr*np.sqrt(np.clip(1-(s*np.sin(inc))**2,0,None)),np.sign(s)
def peri(P,e,w,T,side): return T-(tc(P,e,w,0.,side))
def light(t,p):   # p: P e w T side r1 r2 inc J ua ub ; returns light with star shares
    P,e,w,T,side,r1,r2,inc,J,u,v,u_,v_=p;tp=peri(P,e,w,T,side);d,s=sky(t,P,e,w,tp,inc);F1=r1*r1*(1-u/3-v/6);F2=J*r2*r2*(1-u_/3-v_/6);l=F2/(F1+F2);y=np.ones(len(t));a=s>0;y[a]-=(1-l)*cover(d[a],r1,r2,u,v);y[~a]-=l*cover(d[~a],r2,r1,u_,v_);return y,l
def tessecl(tic,P,T,phases,half=1.2,binm=10,skip=()):
    g=RR[tic]['gaia_dr4'];W=[]
    for f in sorted(glob.glob(f'/home/claude/rv/le/lc/{g}/*.fits')+glob.glob(f'/home/claude/rv/we/lc/{g}/*.fits')):
        h=fits.open(f);d=h[1].data;S=int(os.path.basename(f)[1:5]);qlp='QLP' in f
        if S in skip: continue
        t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']);q=q&~4096 if qlp else q;k=np.isfinite(t+y)&(q==0);t,y=t[k],y[k]
        if len(t)<100: continue
        cr=h[1].header.get('CROWDSAP');cr=float(cr) if cr not in(None,'') else np.nan;ex=np.median(np.diff(t))*1440;m=np.median(y)
        for ip,ph in enumerate(phases):
            for n in range(int((t[0]-T)/P)-2,int((t[-1]-T)/P)+3):
                c=T+(n+ph)*P;a=abs(t-c)<half
                if a.sum()<30: continue
                x,z=t[a],y[a]/m
                if ex<binm*.8: b=np.floor(x*1440/binm).astype(int);u,i=np.unique(b,return_inverse=True);x=np.array([x[i==j].mean() for j in range(len(u))]);z=np.array([np.median(z[i==j]) for j in range(len(u))])
                W.append(dict(S=S,qlp=qlp,cr=cr,kind=ip,n=n,t=x,y=z,ex=max(ex,min(binm,30)),c=c))
    return W
class Star:
    def __init__(s,tic,side,phases,half=1.2,binm=10,ld=(.3,.25),skip=(),lap=None,T=None,fl3=True):
        r=RR[tic];s.tic=tic;s.D=data(tic);s.P=lap or float(r['lap_d']);s.T=T or float(r['eclipse_btjd']);s.side=side;s.W=tessecl(tic,s.P,s.T,phases,half,binm,skip);s.ld=ld;s.jr=1.;s.ja=.05;s.jl=None;s.keep=None
        s.sec=sorted({w['S'] for w in s.W});s.l3=[S for S in s.sec if any(w['S']==S and (w['qlp'] or not np.isfinite(w['cr'])) for w in s.W)];s.nl=len(s.l3) if fl3 else 0
    N='P h k T K r1 r2 cosi J a0 Om du'.split()
    def orbit(s,p): e=np.hypot(p[1],p[2]);return p[0],min(e,.97),np.arctan2(p[2],p[1]),p[3]
    def res(s,p,parts=False):
        P,e,w,T=s.orbit(p);K,r1,r2,ci,J,a0,Om,du=p[4:12];inc=np.arccos(np.clip(ci,-1,1));tp=peri(P,e,w,T,s.side)
        t,v,sv=s.D['rv'];W=1/np.hypot(sv,s.jr);m=K*rvm(t,P,e,w,tp);g=np.sum(W*W*(v-m))/np.sum(W*W);R1=(v-m-g)*W
        ta,psi,pf,wa,_=s.D['as'];X=asd(ta,psi,pf,P,e,tp);o,O=w,Om;ct,st,cO,sO=np.cos(o),np.sin(o),np.cos(O),np.sin(O);c=np.cos(inc)
        A,B,F,G=a0*(ct*cO-st*sO*c),a0*(ct*sO+st*cO*c),a0*(-st*cO-ct*sO*c),a0*(-st*sO+ct*cO*c);y=wa-X[:,5:]@np.array([A,B,F,G]);k=s.keep if s.keep is not None else np.ones(len(ta),bool);q=np.linalg.lstsq(X[k,:5],y[k],rcond=None)[0];R2=((y-X[:,:5]@q)/s.ja)[k]
        L=[];lt=0
        for w_ in s.W:
            ex=w_['ex']/1440;tt=(w_['t'][:,None]+np.array([-.375,-.125,.125,.375])*ex).ravel();yy,lt=light(tt,(P,e,w,T,s.side,r1,r2,inc,J,s.ld[0]+du,s.ld[1],s.ld[0]+du,s.ld[1]));yy=yy.reshape(-1,4).mean(1);l3=p[12+s.l3.index(w_['S'])] if s.nl and w_['S'] in s.l3 else (1-w_['cr'] if np.isfinite(w_['cr']) else 0);yy=yy*(1-l3)+l3
            x=(w_['t']-w_['c']);Z=np.c_[yy,yy*x,yy*x*x];z=np.linalg.lstsq(Z,w_['y'],rcond=None)[0];rr=w_['y']-Z@z;w_['m']=Z@z;w_['z']=z;w_['yy']=yy;L.append(rr/w_.get('s',.001))
        s.q=q;s.g=g;s.lt=lt
        if parts: return R1,R2,L
        pr=[du/.1]+[(p[12+i]-.05)/.1 for i in range(s.nl)];return np.r_[R1,R2,np.concatenate(L) if L else [],pr]
    def fit(s,p0,rounds=4,free=None,verbose=0):
        p=np.array(p0,float);p=np.r_[p,[.03]*s.nl] if len(p)==12 else p;lb=np.array([p[0]*.99,-.95,-.95,p[3]-3,0,1e-4,1e-4,-.2,0,0,-20,-.5]+[-.3]*s.nl);ub=np.array([p[0]*1.01,.95,.95,p[3]+3,200,.4,.4,.2,30,50,20,.5]+[.8]*s.nl);xs=np.array([1e-3,.01,.01,.005,.3,.001,.001,.003,.03,.01,.03,.05]+[.03]*s.nl)
        for rd in range(rounds):
            r=least_squares(s.res,np.clip(p,lb+1e-9,ub-1e-9),bounds=(lb,ub),x_scale=xs,loss='soft_l1',f_scale=3.,max_nfev=60,diff_step=1e-5);p=r.x;a,b,L=s.res(p,True)
            t,v,sv=s.D['rv'];rv=a*np.hypot(sv,s.jr);s.jr=np.sqrt(max(.05**2,(1.48*np.median(abs(rv)))**2-np.median(sv)**2));rb=b*s.ja;s.ja=max(.02,1.48*np.median(abs(rb))*np.sqrt(len(rb)/max(len(rb)-9,5)))
            if s.keep is None or rd==1: 
                s_k=np.ones(len(s.D['as'][0]),bool);kk=s.keep if s.keep is not None else s_k.copy();idx=np.where(kk)[0];s_k[:]=kk;s_k[idx[abs(rb)>5*s.ja]]=False;s.keep=s_k
            for w_,x in zip(s.W,L): x=x*w_.get('s',.001);w_['s']=max(1.48*np.median(abs(x-np.median(x))),1e-4)
        r=least_squares(s.res,np.clip(p,lb+1e-9,ub-1e-9),bounds=(lb,ub),x_scale=xs,loss='soft_l1',f_scale=3.,max_nfev=80,diff_step=1e-5);s.p=r.x;s.J_=r.jac;H=r.jac.T@r.jac;s.C=np.linalg.pinv(H,rcond=1e-14);return r
def derive(s,p,q,dT=None):
    P,e,w,T=s.orbit(p);inc=np.arccos(p[7]);a1=p[4]*P*86400*np.sqrt(1-e*e)/2/np.pi/1.495978707e8/np.sin(inc);r1,r2,J=p[5],p[6],p[8];a0=p[9]/q[2];return dict(P=P,e=e,w=np.degrees(w),inc=np.degrees(inc),a1=a1,a0=a0,r1=r1,r2=r2,J=J,lT=J*r2*r2/(r1*r1+J*r2*r2),plx=q[2])
