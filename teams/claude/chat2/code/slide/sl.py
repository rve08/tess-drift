
import os,csv,glob,json,sys,time,numpy as np
from scipy.optimize import least_squares
W='/home/claude/rv/sl';G=W+'/gpt/';tau=2*np.pi
L=list(csv.DictReader(open(glob.glob(G+'**/speed_leads_without_gaia_orbit.csv',recursive=True)[0])))
BY={r['tic']:r for r in L}
AU=499.004784  # light seconds
def asas(tic):
    p=G+f'cache/slide/{tic}_asas.csv'
    if not os.path.exists(p): p=G+f'gemini/cache/hidden/asassn_{tic}.csv'
    rows=[r for r in csv.DictReader(l for l in open(p) if not l.startswith('#')) if r['quality']=='0' and r['detected']=='1' and r['mag_err'] and 0<float(r['mag_err'])<.08]
    t=np.array([float(r['bjd']) for r in rows])-2457000+1802.5+32/86400/1e9;m=np.array([float(r['mag']) for r in rows]);e=np.array([float(r['mag_err']) for r in rows]);c=np.array([r['band']+r['camera'] for r in rows]);b=np.array([r['band'] for r in rows])
    return t,m,np.hypot(e,.01),c,b
def clock(tic,H=None,chunk=None,pre=None,P0=None):
    """times of the pair's clock from ASAS-SN: chunks of ~100 d, seconds late against a constant beat"""
    t,m,e,c,b=asas(tic);P=float(BY[tic]['P_in']);k=np.zeros(len(t),bool)
    for x in np.unique(c):
        i=c==x
        if i.sum()>=60: k|=i
    t,m,e,c,b=[v[k] for v in (t,m,e,c,b)];w=1/e;P_in=P;cs=np.unique(c);C=(c[:,None]==cs)*1.;bands=[x for x in 'Vg' if (b==x).sum()>150];tm=t.mean()
    def des(ph,H):
        z=tau*ph[:,None]*np.arange(1,H+1);h=np.c_[np.sin(z),np.cos(z)];d=np.c_[np.cos(z)*tau*np.arange(1,H+1),-np.sin(z)*tau*np.arange(1,H+1)]
        return np.concatenate([h*(b==x)[:,None] for x in bands],1),np.concatenate([d*(b==x)[:,None] for x in bands],1)
    T=np.ptp(t);best=(1e99,P)
    pl=pre(t) if pre else 0*t
    for f in ([1/P0] if P0 else 1/P+np.linspace(-1,1,161)*max(4/T,2e-5/P)):
        h,_=des(f*(t-tm)-pl*f/86400,4);A=np.c_[C,h]*w[:,None];r=m*w-A@np.linalg.lstsq(A,m*w,rcond=None)[0];q=np.sum(np.minimum(r*r,25))
        if q<best[0]: best=(q,1/f)
    if not P0 and P>1:
        # narrow eclipses: 24 waves and a finer grid
        b2=(1e99,P)
        for f in 1/P_in+np.arange(-1,1,.01)*.75/T:
            h,_=des(f*(t-tm),24);A=np.c_[C,h]*w[:,None];M=A.T@A+np.eye(A.shape[1])*1e-3*np.trace(A.T@A)/A.shape[1]*1e-3;r=m*w-A@np.linalg.solve(M,A.T@(m*w));q=np.sum(np.minimum(r*r,25))
            if q<b2[0]: b2=(q,1/f)
        if b2[0]<best[0]-40*max(1,best[0]/len(t))*np.log(len(t))*0.5: best=b2
    P=best[1]
    if H is None:
        # number of harmonics by BIC
        b0=(1e99,4)
        for h_ in (4,6,8,12,16,24,36):
            h,_=des((t-tm-pl/86400)/P,h_);A=np.c_[C,h]*w[:,None];r=m*w-A@np.linalg.lstsq(A,m*w,rcond=None)[0];q=np.sum(np.minimum(r*r,25))/max(1,np.median(r*r)/.455)+A.shape[1]*np.log(len(t))
            if q<b0[0]: b0=(q,h_)
        H=b0[1]
    edges=np.arange(t.min(),t.max()+1,chunk or 100);ci=np.digitize(t,edges)-1;ph=(t-tm)/P;late0=pl/86400/P;late=late0.copy()
    ids=[i for i in np.unique(ci) if (ci==i).sum()>=25];sh=dict.fromkeys(ids,0.)
    for it in range(12):
        h,d=des(ph-late,H);A=np.c_[C,h]*w[:,None];co=np.linalg.lstsq(A,m*w,rcond=None)[0];r=m-np.c_[C,h]@co;s=max(1,np.sqrt(np.median((r*w)**2)/.455));w=1/(e*s)/np.sqrt(1+(r/e/s/3)**2);g=-(d@co[C.shape[1]:])
        out=[]
        for i in ids:
            j=ci==i;a=np.sum((g[j]*w[j])**2)
            if a==0: continue
            dx=np.sum(g[j]*w[j]**2*r[j])/a;dx=np.clip(dx,-.01,.01);sh[i]+=dx;out.append((np.average(t[j],weights=(g[j]*w[j])**2+1e-30),sh[i],1/np.sqrt(a),j.sum()))
        for i in ids: late[ci==i]=late0[ci==i]+sh[i]
        x=np.array(out);X=np.c_[np.ones(len(x)),x[:,0]-tm]/x[:,2:3];q=np.linalg.lstsq(X,x[:,1]/x[:,2],rcond=None)[0]
        late=late-0
    # errors from the scatter of the residuals, 10-day blocks
    E=[]
    for i in ids:
        j=ci==i;a=np.sum((g[j]*w[j])**2)
        if a==0: E.append(np.nan);continue
        bl=np.unique(np.floor(t[j]/5),return_inverse=True)[1];v=np.bincount(bl,g[j]*w[j]**2*r[j]);E.append(max(1/np.sqrt(a),np.sqrt(np.sum(v**2))/a))
    x=x[np.isfinite(E)];E=np.array(E)[np.isfinite(E)];h,_=des(np.arange(len(t))%400/400.,H)
    return dict(t=x[:,0],y=x[:,1]*P*86400+(pre(x[:,0]) if pre else 0),e=E*P*86400,n=x[:,3],P=P,H=H,depth=np.ptp((np.c_[C*0,des(ph,H)[0]]@co)),N=len(t),band=''.join(bands))
def shape(t,P,e,w,M0):
    """thrown on the sky and along the sight: X,Y in the plane of the orbit with w turned in; V=+away; dV speed"""
    M=tau*(t-2600)/P+M0;E=M+e*np.sin(M)
    for _ in range(12): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=np.cos(E)-e;y=np.sqrt(1-e*e)*np.sin(E);cw,sw=np.cos(w),np.sin(w);dE=1/(1-e*np.cos(E))
    return x*cw-y*sw,x*sw+y*cw,(-np.sin(E)*sw+np.sqrt(1-e*e)*np.cos(E)*cw)*dE
class S:
    def __init__(s,tic,clk=True):
        s.tic=tic;s.r=BY[tic];z=np.load(G+f"cache/slide/{s.r['gaia_dr4']}.npz");a,b=z['a'],z['b'];s.sol=json.loads(str(z['sol']))
        a=a[:,np.isfinite(a[:6].sum(0))&(a[2]<3)];
        for _ in range(3):
            x=(a[0]-2600)/1000;sn,cs=np.sin(a[3]),np.cos(a[3]);X=np.c_[sn,cs,x*sn,x*cs,a[4]];r=a[1]-X@np.linalg.lstsq(X,a[1],rcond=None)[0];sd=max(.15,1.4826*np.median(abs(r-np.median(r))));a=a[:,abs(r-np.median(r))<8*sd]
        s.t,s.y,s.e,s.th,s.pf,s.g=a[:6];s.dn=10**(.4*(s.g-np.percentile(s.g,10)))-1;s.rt,s.ry,s.re=b;s.sa=.075;s.sr=1.5;s.se=0.;s.nb=4
        s.c=None
        if clk:
            try: s.c=clock(tic);s.se=2.
            except Exception as x: s.cerr=repr(x)
        x=(s.t-2600)/1000;s.sn,s.cs=np.sin(s.th),np.cos(s.th);s.B=np.c_[s.sn,s.cs,x*s.sn,x*s.cs,s.pf];s.Bd=s.B*s.dn[:,None]
        z=tau*(s.rt-2600)/float(s.r['P_in']);s.R=np.c_[np.ones(len(z)),np.sin(z),np.cos(z)]
        if s.c is not None:
            z=(s.c['t']-3500)/1000;s.O=np.c_[np.ones(len(z)),z,z*z];k=np.isfinite(s.c['y'])&(s.c['e']<np.inf);s.ok=k
    def pos(s,q,om,ci):
        X,Y,_=shape(s.t,*q);co,so=np.cos(om),np.sin(om)
        # east, north: node direction om, tilt ci
        E=X*so+Y*ci*co;N=X*co-Y*ci*so
        return E*s.sn+N*s.cs
    def lin(s,A,y,w):
        A=A*w[:,None];c,_,_,_=np.linalg.lstsq(A,y*w,rcond=None);return c,y*w-A@c
    def parts(s,p,use='SPE',tie=False):
        q=(p[0]*1000,p[1],p[2],p[3]);out=[];C={}
        if 'E' in use and tie:
            V=shape(s.c['t'],*q)[1];cE,_=s.lin(np.c_[s.O,V],s.c['y'],1/np.hypot(s.c['e'],s.se));ap=abs(cE[3])/AU/np.sqrt(1-p[5]**2);o=s.pos(q,p[4],p[5]);c,r=s.lin(np.c_[s.B,-o*(1+s.dn),s.Bd[:,:s.nb]] if s.nb else np.c_[s.B,-o*(1+s.dn)],s.y-s.plx0*ap*o,1/np.hypot(s.e,s.sa));C['P']=np.r_[c[:5],s.plx0*ap-c[5],-c[5],c[6:]];out.append(r)
        elif 'P' in use:
            o=s.pos(q,p[4],p[5]);C['P'],r=s.lin(np.c_[s.B,o,o*s.dn,s.Bd[:,:s.nb]] if s.nb else np.c_[s.B,o,o*s.dn],s.y,1/np.hypot(s.e,s.sa));out.append(r)
        if 'S' in use:
            v=shape(s.rt,*q)[2];C['S'],r=s.lin(np.c_[s.R,v],s.ry,1/np.hypot(s.re,s.sr));out.append(r)
        if 'E' in use and s.c is not None:
            V=shape(s.c['t'],*q)[1];C['E'],r=s.lin(np.c_[s.O,V],s.c['y'],1/np.hypot(s.c['e'],s.se));out.append(r)
        return out,C
    def fit(s,use='SPE',starts=None,n=3,tie=False,noise=True):
        lo=[.012,0,-20,-20,-20,-.999];hi=[20,.9,20,20,20,.999];S0=[]
        if starts is None:
            starts=[]
            for z in s.sol:
                P,e,m,w=z['q']
                for ci in (-.5,.5):
                    for om in (0,1.57): starts.append([P/1000,min(e,.85),w,m,om,ci])
        for it in range(3 if noise else 1):
            f=lambda p:np.concatenate(s.parts(p,use,tie)[0]);res=[]
            for p0 in starts:
                p0=np.clip(p0,np.array(lo)+1e-6,np.array(hi)-1e-6)
                try: z=least_squares(f,p0,bounds=(lo,hi),x_scale=[p0[0]*.1,.1,.5,.5,.5,.3],loss='soft_l1',f_scale=3,max_nfev=60 if it==0 else 200)
                except Exception: continue
                res.append(z)
            res.sort(key=lambda z:z.cost);z=res[0];o,C=s.parts(z.x,use,tie)
            if not noise: break
            # noise so that each set has spread 1
            for r,name in zip(o,[c for c in 'PSE' if c in use and (c!='E' or s.c is not None)]):
                rob=1.4826*np.median(abs(r));rob=max(rob,.5*np.std(r))*np.sqrt(len(r)/max(1,len(r)-{'P':9+s.nb,'S':6,'E':5}[name]))
                if name=='P': md=np.median(s.e);tot=rob*np.hypot(md,s.sa);s.sa=max(.02,np.sqrt(max(0,tot**2-md**2)))
                if name=='S': md=np.median(s.re);tot=rob*np.hypot(md,s.sr);s.sr=max(.3,np.sqrt(max(0,tot**2-md**2)))
                if name=='E': md=np.median(s.c['e']);tot=rob*np.hypot(md,s.se);s.se=max(1,np.sqrt(max(0,tot**2-md**2)))
            starts=[r.x for r in res[:2]]
        J=z.jac;s.cov=np.linalg.pinv(J.T@J);s.p=z.x;s.C=C;s.cost=z.cost;s.res=o;return z
    def sizes(s,p,use='SPE',tie=False):
        """pair's path in AU from positions, from the clock; third star's from the speeds"""
        o,C=s.parts(p,use,tie);P,e,ci=p[0]*1000,p[1],p[5];si=np.sqrt(1-ci*ci);d=dict(P=P,e=e,ci=ci)
        if 'P' in C: d['plx']=C['P'][4];d['ap_pos']=(C['P'][5]-C['P'][6])/C['P'][4];d['slide']=-C['P'][6]
        if 'S' in C: K=C['S'][3];d['K']=K;d['a_rv']=K*P*86400/tau/149597870.7/si;d['Kstd']=K/np.sqrt(1-e*e);d['inner']=np.hypot(*C['S'][1:3])
        if 'E' in C: d['A']=C['E'][3];d['ap_clk']=C['E'][3]/AU/si
        return d
    def mc(s,use='SPE',n=300,seed=1,tie=False):
        """bootstrap-free errors: draw the nonlinear numbers from the fit's covariance, the linear ones from theirs"""
        rng=np.random.default_rng(seed);U=[]
        w,v=np.linalg.eigh(s.cov);w=np.clip(w,0,None);D=(v*np.sqrt(w))@rng.standard_normal((6,n))
        for i in range(n):
            p=s.p+D[:,i];p[1]=np.clip(p[1],0,.95);p[5]=np.clip(p[5],-.999,.999);p[0]=max(p[0],.012);U.append(list(s.sizes(p,use,tie).values()))
        return np.array(U)

    def reclock(s):
        """measure the clock again with the orbit's wave taken out first, so that the 100-day chunks don't smear it"""
        q=(s.p[0]*1000,)+tuple(s.p[1:4]);A=s.C['E'][3];a=s.c;s.c=clock(s.tic,pre=lambda t:A*shape(t,*q)[1],P0=a['P'],H=a['H']);z=(s.c['t']-3500)/1000;s.O=np.c_[np.ones(len(z)),z,z*z]
    def shift_test(s,n=2000):
        """does the light centre move with the orbit during eclipses, beyond a fixed and a moving blend"""
        q=(s.p[0]*1000,)+tuple(s.p[1:4]);X,Y,_=shape(s.t,*q);F=np.c_[X*s.sn,X*s.cs,Y*s.sn,Y*s.cs];w=1/np.hypot(s.e,s.sa);A=np.c_[s.B,F,s.Bd]*w[:,None];Q=np.linalg.qr(A)[0];y=s.y*w;r=y-Q@(Q.T@y);D=F*(s.dn*w)[:,None];D=D-Q@(Q.T@D);U=np.linalg.qr(D)[0]
        g=np.sum((U.T@r)**2);left=(r@r-g)/max(1,len(y)-A.shape[1]-4);day=np.unique(np.floor(s.t),return_inverse=True)[1];rng=np.random.default_rng(3);sg=rng.choice([-1,1],(n,day.max()+1))[:,day];null=np.sum(((sg*r)@U)**2,1)
        r0=y-np.linalg.lstsq(np.c_[s.B,F]*w[:,None],y,rcond=None)[0]@(np.c_[s.B,F]*w[:,None]).T;fixed=(r0@r0-r@r)/max(left,1e-9)
        return g/max(1,left),(1+np.sum(null>=g))/(n+1),fixed,left
    def clock_test(s,n=1000):
        """wave of the S+P orbit in the clock against invented orbits"""
        w=1/np.hypot(s.c['e'],s.se);Q=np.linalg.qr(s.O*w[:,None])[0];y=s.c['y']*w;y=y-Q@(Q.T@y)
        def gain(q):
            v=shape(s.c['t'],*q)[1]*w;v=v-Q@(Q.T@v);return (y@v)**2/(v@v),(y@v)/(v@v),v@v
        q=(s.p[0]*1000,)+tuple(s.p[1:4]);g,A,vv=gain(q);sc=max(1,(y@y-g)/(len(y)-5));rng=np.random.default_rng(4)
        N=[gain((np.exp(rng.uniform(np.log(300),np.log(15000))),rng.uniform(0,.8),rng.uniform(0,tau),rng.uniform(0,tau)))[0] for _ in range(n)]
        return dict(A=A,sig=np.sqrt(g/sc),share=g/(y@y),better=np.mean(np.array(N)>=g))
def whole(tic,say=True):
    t0=time.time();s=S(tic);o=dict(tic=tic,N=len(s.t),nrv=len(s.rt))
    s.fit('SP');o['SP']=s.sizes(s.p,'SP');o['shift'],o['shift_p'],o['fixed'],_=s.shift_test();o['sa'],o['sr']=s.sa,s.sr
    psp=s.p.copy()
    if s.c is not None and np.median(s.c['e'])>1500: s.cerr='clock too coarse, %.0f s'%np.median(s.c['e']);s.c=None
    if s.c is not None and len(s.c['t'])>=8:
        _,C=s.parts(psp,'SPE');s.C=C;s.reclock();s.se=2.;w=1/s.c['e'];_,r=s.lin(np.c_[s.O,shape(s.c['t'],psp[0]*1000,*psp[1:4])[1]],s.c['y'],w);s.se=np.sqrt(max(0,np.var(r/w)-np.median(s.c['e'])**2))
        o['clk']=s.clock_test();o['nchunk']=len(s.c['t']);o['span']=np.ptp(s.c['t'])
        st=[psp]+[[z['q'][0]/1000,min(z['q'][1],.85),z['q'][3],z['q'][2],om,ci] for z in s.sol for om in (0,1.57) for ci in (-.5,.5)]
        s.fit('SPE',st);s.reclock();s.fit('SPE',[s.p]);o['ALL']=s.sizes(s.p);m=s.mc();o['err']=dict(zip(o['ALL'],((np.percentile(m,84,0)-np.percentile(m,16,0))/2).tolist()))
        k=list(o['ALL']);si=np.sqrt(1-m[:,k.index('ci')]**2);x=abs(m[:,k.index('ap_pos')])*si;y=abs(m[:,k.index('A')])/AU;o['path_pos']=[np.median(x),np.std(x)];o['path_clk']=[np.median(y),np.std(y)]
        s.plx0=s.C['P'][4];free=sum(np.sum(r**2) for r in s.res);pf=s.p.copy();P1=[]
        for om in (pf[4],pf[4]+np.pi):
            for ci in (pf[5],-.7,-.3,.3,.7): P1.append(np.r_[pf[:4],om,ci])
        s.fit('SPE',P1,tie=True,noise=False);o['tied']=s.sizes(s.p,'SPE',True);o['tie_cost']=sum(np.sum(r**2) for r in s.res)-free;mt=s.mc(tie=True);k=list(o['tied']);D=dict(zip(k,mt.T))
        a3=abs(D['a_rv']);ap=abs(D['ap_clk']);a=a3+ap;Mt=a**3/(D['P']/365.25)**2;f=D['slide']/D['plx']/a
        for nm,x in dict(P=D['P'],e=D['e'],tilt=np.degrees(np.arccos(D['ci'])),ap=ap,a3=a3,light3=f,Mtot=Mt,m3=Mt*ap/a,mpair=Mt*a3/a,sep_mas=a*D['plx']).items(): o['T_'+nm]=np.percentile(x,[50,16,84]).tolist()
        o['p_tied']=s.p.tolist();c4=sum(np.sum(r**2) for r in s.res);s.nb=0;s.fit('SPE',[s.p,pf]+[np.r_[s.p[:4],s.p[4]+x,y] for x in (0,np.pi) for y in (-.6,-.2,.2,.6)],tie=True,noise=False);o['blend_need']=sum(np.sum(r**2) for r in s.res)-c4;mt=s.mc(tie=True);D=dict(zip(k,mt.T))
        a3=abs(D['a_rv']);ap=abs(D['ap_clk']);a=a3+ap;Mt=a**3/(D['P']/365.25)**2;f=D['slide']/D['plx']/a
        for nm,x in dict(P=D['P'],e=D['e'],tilt=np.degrees(np.arccos(D['ci'])),ap=ap,a3=a3,light3=f,Mtot=Mt,m3=Mt*ap/a,mpair=Mt*a3/a,sep_mas=a*D['plx'],plx=D['plx']).items(): o['Z_'+nm]=np.percentile(x,[50,16,84]).tolist()
        o['p_zero']=s.p.tolist();s.nb=4;s.p=pf;s.res,s.C=s.parts(pf,'SPE');o['se']=s.se;o['shift2']=s.shift_test()[:2]
        d=o['ALL'];o['cost']=[float(np.sum(r**2)) for r in s.res]
        a3=d['a_rv'];ap=abs(d['A'])/AU/np.sqrt(1-d['ci']**2);sgn=-1 if d['A']*d['K']<0 else 1;o['speeds_of']='third star' if sgn<0 else 'pair'
    else: o['cerr']=getattr(s,'cerr','few chunks')
    o['p']=s.p.tolist();o['sec']=time.time()-t0;o=json.loads(json.dumps(o,default=float))
    if say: print(json.dumps({k:(v if not isinstance(v,float) else round(v,4)) for k,v in o.items()},default=float),flush=True)
    return o,s
