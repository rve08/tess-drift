"""kill_nodes.md: three cells, run in this order. Paths are those of claude1's cloud folder."""

import pandas as pd, numpy as np, ast, json, glob, warnings
from scipy.optimize import minimize
warnings.filterwarnings('ignore')
W='/home/claude/tess-drift/bulk/'; U='/mnt/user-data/uploads/tess-drift/teams/deepseek/cache/fresh_idea_%d_EPOCH_ASTROMETRY.csv'
S={'291145873':1855731952724491520,'333127661':6125284724652588544,'25923921':1992934511195684096,'309434176':5195173405946549376,'265613590':6509024934249557376}
# pair clock and outer lap: gaia_pairs_with_third_body.csv (period, eclipse date, depth1, depth2, dur1, dur2, lap, e)
C={'291145873':(3.2394377,961.6426,.168,.025,.381,.365,2299.23,.426),'333127661':(7.8943794,956.8614,.261,np.nan,.428,np.nan,2024.1,.126),
   '25923921':(14.9383903,979.8785,.26,.244,.636,.743,1712.83,.348),'309434176':(3.8187445,1035.5691,.386,.003,.274,.827,1081.1,.2),'265613590':(4.8179609,851.1852,.099,.002,.302,1.909,793.33,.251)}
D=86400e9
def lst(s): 
    if not isinstance(s,str): return np.array([])
    return np.array([np.nan if x.strip() in('null','None','','NaN','nan') else (1. if x.strip()=='true' else 0. if x.strip()=='false' else float(x)) for x in s.strip('()[]').split(',')])
def load(sid):
    d=pd.read_csv(U%sid,comment='#'); R=[]
    for _,r in d.iterrows():
        t=lst(r.obs_time_tcb); x=lst(r.centroid_pos_al); s=lst(r.centroid_pos_error_al); u=lst(r.used_by_agis_al); p=lst(r.scan_pos_angle)
        n=min(map(len,(t,x,s,p))) if len(x) else 0
        if n==0: continue
        if len(u)!=len(x): u=np.ones(len(x))
        ok=np.isfinite(x)&np.isfinite(s)&(s>0)&(u==1)
        if ok.sum()<3: continue
        # median-clipped mean of the CCDs of one visit; error from the larger of formal and seen scatter
        q=x[ok]; e=s[ok]; m=np.median(q); g=abs(q-m)<5*max(1.4826*np.median(abs(q-m)),.02); q=q[g]; e=e[g]; w=1/e**2
        mu=(w*q).sum()/w.sum(); se=max(1/np.sqrt(w.sum()),q.std(ddof=1)/np.sqrt(len(q)) if len(q)>2 else 0)
        tt=(np.nanmean(t[ok][g])+float(r.obs_time_bary_corr))/D+2455197.5-2457000
        R.append((tt,np.radians(np.nanmean(p[ok][g])),float(r.parallax_factor_al),mu,se,len(q)))
    return np.array(R)
def kep(t,P,e,T):
    M=2*np.pi*(t-T)/P; E=M+e*np.sin(M)
    for _ in range(60): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
def base(t,psi,f,P,e,T):
    s,c=np.sin(psi),np.cos(psi); y=(t-936.875)/365.25; X,Y=kep(t,P,e,T)
    return np.c_[s,c,y*s,y*c,f,X*s,X*c,Y*s,Y*c]
def lsq(A,x,w): 
    b,*_=np.linalg.lstsq(A*w[:,None],x*w,rcond=None); r=(x-A@b)*w; return b,(r**2).sum()
out={}
for tic,sid in S.items():
    Pi,T0,d1,d2,u1,u2,Po,eo=C[tic]; z=load(sid); N0=len(z)
    ph=((z[:,0]-T0)/Pi+.5)%1-.5; half=max(.06,.6*u1/Pi); keep=(abs(ph)>half)&(abs(abs(ph)-.5)>half)   # leave out visits near both eclipses (round orbit)
    z=z[keep]; t,psi,f,x,se,n=z.T; 
    # robust: best outer orbit without the pair's motion, jitter so that misfit per free number = 1
    def fit(ex,j,p0):
        w=1/np.sqrt(se**2+j*j)
        def c(p):
            if not(.3*Po<p[0]<3*Po and 0<=p[1]<.95): return 1e12
            A=base(t,psi,f,*p); A=A if ex is None else np.c_[A,ex]; return lsq(A,x,w)[1]
        b=None
        for T in ([p0[2]] if len(p0)==3 and p0[3:]==() and p0[2] is not None else np.linspace(0,1,12)[:-1]*Po+300):
            r=minimize(c,[p0[0],p0[1],T],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-4,maxiter=1500,initial_simplex=[[p0[0],p0[1],T],[p0[0]*1.03,p0[1],T],[p0[0],min(p0[1]+.05,.9),T],[p0[0],p0[1],T+.04*Po]]))
            if b is None or r.fun<b.fun: b=r
        return b
    j=.05; b=fit(None,j,(Po,eo,None)); dof=len(t)-12
    for _ in range(6):
        lo,hi=0,3.
        A=base(t,psi,f,*b.x)
        for _ in range(40):
            m=(lo+hi)/2; w=1/np.sqrt(se**2+m*m); lo,hi=(m,hi) if lsq(A,x,w)[1]>dof else (lo,m)
        j=(lo+hi)/2; b=fit(None,j,(b.x[0],b.x[1],b.x[2]))
    w=1/np.sqrt(se**2+j*j); p=b.x
    # outer orbit left free in all its numbers: add the derivative columns
    B=base(t,psi,f,*p); co=lsq(B,x,w)[0]; dv=[]
    for i,h in enumerate((1.,1e-3,1.)):
        q=p.copy(); q[i]+=h; q2=p.copy(); q2[i]-=h; dv.append((base(t,psi,f,*q)@co-base(t,psi,f,*q2)@co)/(2*h))
    B=np.c_[B,np.array(dv).T]; Q,_=np.linalg.qr(B*w[:,None]); r0=x*w-Q@(Q.T@(x*w)); c0=(r0**2).sum()
    sn,cs=np.sin(psi),np.cos(psi)
    def drop(P,T,both=False):
        a=2*np.pi*(t-T)/P; G=np.c_[np.sin(a)*sn,np.sin(a)*cs]
        if both: G=np.c_[G,np.cos(a)*sn,np.cos(a)*cs]
        G=G*w[:,None]; G=G-Q@(Q.T@G); H=G.T@G; g=G.T@r0; b=np.linalg.solve(H,g); return g@b,b,np.linalg.inv(H)
    ds,bs,Vs=drop(Pi,T0); d4,b4,V4=drop(Pi,T0,True)
    rng=np.random.default_rng(7); F=[]
    while len(F)<20000:
        P=np.exp(rng.uniform(np.log(3),np.log(30)))
        if min(abs(P/Pi-1),abs(P/Pi-2),abs(P/Pi-.5)*2)<.02: continue
        F.append(drop(P,rng.uniform(0,P))[0])
    F=np.array(F); pv=(1+(F>=ds).sum())/(1+len(F))
    H=[]
    for h in (t<np.median(t),t>=np.median(t)):       # both halves, outer orbit held from the whole set
        a=2*np.pi*(t-T0)/Pi; G=np.c_[np.sin(a)*sn,np.sin(a)*cs]*w[:,None]; K=np.c_[(np.c_[sn,cs])*w[:,None],G][h]; bb=np.linalg.lstsq(K,r0[h],rcond=None)[0]; V=np.linalg.inv(K.T@K); H.append((bb[2:],V[2:,2:]))
    dd=H[0][0]-H[1][0]; hs=float(dd@np.linalg.inv(H[0][1]+H[1][1])@dd)
    A_=np.hypot(*bs); g=bs/A_; eA=np.sqrt(g@Vs@g); pa=np.degrees(np.arctan2(bs[0],bs[1]))%360; gp=np.array([bs[1],-bs[0]])/A_**2; epa=np.degrees(np.sqrt(gp@Vs@gp))
    cc=b4[2:]; Vc=V4[2:,2:]; along=cc@g; ealong=np.sqrt(g@Vc@g); across=cc@np.array([-g[1],g[0]]); eac=np.sqrt(np.array([-g[1],g[0]])@Vc@np.array([-g[1],g[0]]))
    out[tic]=dict(visits=N0,used=len(t),jitter=round(j,4),med_err=round(float(np.median(se)),4),outer=[round(float(v),3) for v in p],drop_sin=round(ds,1),drop4=round(d4,1),p_fake=pv,fake99=round(float(np.quantile(F,.99)),1),fakemax=round(F.max(),1),A=round(A_,4),eA=round(eA,4),PA=round(pa,1),ePA=round(epa,1),cos_along=(round(along,4),round(ealong,4)),cos_across=(round(across,4),round(eac,4)),cos_chi2=round(float(cc@np.linalg.inv(Vc)@cc),2),halves=[(round(float(np.hypot(*h[0])),3),round(float(np.degrees(np.arctan2(*h[0]))%360),0)) for h in H],halves_chi2=round(hs,2),TI=[round(float(v),4) for v in co[5:9]],plx=round(float(co[4]),3))
    print(tic,json.dumps(out[tic],default=float)); np.save(W+'nodes_%s.npy'%tic,z)
json.dump(out,open(W+'nodes_first.json','w'),default=float,indent=1)


# ---------------- next cell ----------------

import sys, json, numpy as np, os
W='/home/claude/tess-drift/bulk/'; sys.path.insert(0,W)
import etv, quadcheck
o=json.load(open(W+'nodes_first.json')); C={'291145873':3.2394377,'333127661':7.8943794,'25923921':14.9383903,'309434176':3.8187445,'265613590':4.8179609}
def kep(t,P,e,T):
    M=2*np.pi*(t-T)/P; E=M+e*np.sin(M)
    for _ in range(60): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
AU=499.004784  # light seconds
res={}
for tic,P in C.items():
    r=o[tic]
    try: z=quadcheck.get(tic,40)
    except Exception as ex: print(tic,'no light',repr(ex)[:200]); continue
    print(tic,'sectors',list(z['prov']) if z else None)
    q=etv.times(int(tic),P,z) if z else None
    if q is None: print(tic,'no times'); continue
    info,L=q; L=[a for a in L if a[3]<300]
    print('  P %.6f d1 %.4f d2 %.4f second at %.4f'%(info['P'],info['d1'],info['d2'],info['ph2']),'| sector:late+-err',' '.join('%d%s:%.0f+-%.0f'%(a[0],a[4],a[2],a[3]) for a in L))
    Po,eo,To=r['outer']; ti=r['TI']; p=np.array(ti[:2]); s=np.array(ti[2:]); a=s@s-p@p; b=-(p@s)   # C^2-H^2=a, C*H=b
    C2=(a+np.hypot(a,2*b))/2; Cz=np.sqrt(C2); Hz=b/Cz if Cz>1e-9 else np.sqrt(max(-a,0)); 
    inc=np.degrees(np.arccos((p[0]*s[1]-p[1]*s[0])/ (np.sqrt(p@p+Cz**2)*np.sqrt(s@s+Hz**2))*1.)) 
    tb=np.array([x[1] for x in L]); y=np.array([x[2] for x in L]); e=np.hypot([x[3] for x in L],5.); k=np.array([x[4] for x in L]); kinds=[c for c in 'ps' if (k==c).sum()>=2]; m=np.isin(k,kinds); tb,y,e,k=tb[m],y[m],e[m],k[m]
    X,Y=kep(tb,Po,eo,To); zz=(Cz*X+Hz*Y)/r['plx']*AU       # seconds late if the pair moves with Gaia's light
    A=np.stack([(k==c).astype(float) for c in kinds]+[(tb-tb.mean())/1000,zz/1.]).T; w=1/e
    for it in range(8):
        f,*_=np.linalg.lstsq(A*w[:,None],y*w,rcond=None); d=(y-A@f); dof=max(len(y)-A.shape[1],1); c2=((d*w)**2).sum()
        if c2<=dof: break
        w=1/np.sqrt(1/w**2+np.average(d**2)*.5)
    V=np.linalg.inv((A*w[:,None]).T@(A*w[:,None])); f0=np.linalg.lstsq(A[:,:-1]*w[:,None],y*w,rcond=None)[0]; d0=y-A[:,:-1]@f0
    print('  outer: |a| %.3f mas incl %.1f; predicted delay +-%.0f s; s=%.3f+-%.3f  rms with %.0f s, without %.0f s, n=%d'%(np.sqrt(p@p+Cz**2),inc,np.hypot(Cz,Hz)/r['plx']*AU,f[-1],np.sqrt(V[-1,-1]),np.sqrt(np.mean(d**2)),np.sqrt(np.mean(d0**2)),len(y)))
    res[tic]=dict(s=float(f[-1]),es=float(np.sqrt(V[-1,-1])),C=float(Cz),H=float(Hz),inc=float(inc),d1=info['d1'],d2=info['d2'],ph2=info['ph2'],Ptess=info['P'],n=len(y),rms1=float(np.sqrt(np.mean(d**2))),rms0=float(np.sqrt(np.mean(d0**2))))
json.dump(res,open(W+'nodes_signs.json','w'),indent=1)


# ---------------- next cell ----------------

import json, numpy as np
W='/home/claude/tess-drift/bulk/'; o=json.load(open(W+'nodes_first.json')); r=json.load(open(W+'nodes_signs.json')); rng=np.random.default_rng(3); N=40000
G={'291145873':1.31,'333127661':.44,'25923921':.49,'309434176':.56,'265613590':.15}   # Gaia's own error on the outer tilt, deg
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
tab={}
for tic in o:
    q=o[tic]; m=r[tic]; ti=np.array(q['TI']); jt=.02*np.hypot(*ti[:2])
    T=ti+rng.normal(0,max(q['eA'],jt),(N,4)); p,s=T[:,:2],T[:,2:]; a=(s**2).sum(1)-(p**2).sum(1); b=-(p*s).sum(1); C=np.sqrt((a+np.hypot(a,2*b))/2); H=b/C
    pa=np.radians(q['PA']+rng.normal(0,q['ePA'],N)); e,n=np.sin(pa),np.cos(pa)                      # direction of the light centre a quarter lap after the main eclipse
    ci=np.radians(rng.normal(0,4,N))                                                             # close pair seen within about 4 deg of edge-on
    Lin=np.c_[-n*np.cos(ci),e*np.cos(ci),np.sin(ci)]
    res={}
    for so in (1,-1):
        P3=np.c_[p,so*C]; S3=np.c_[s,so*H]; Lo=unit(np.cross(P3,S3))
        for si in (1,-1):
            L=Lin.copy(); L*=si; ang=np.degrees(np.arccos(np.clip((L*Lo).sum(1),-1,1))); res[(so,si)]=(np.median(ang),*np.percentile(ang,[16,84]))
    want=int(np.sign(m['s'])); k=(want,1); print(tic,'delay size %.2f+-%.2f'%(m['s'],m['es']),'depths %.3f %.3f second at %.3f'%(m['d1'],m['d2'],m['ph2']))
    print('   all four:',{str(a):[round(float(x),1) for x in v] for a,v in res.items()}); print('   chosen (outer sign from delays, inner: main-eclipse star gives most light):',[round(float(x),1) for x in res[k]])
    tab[tic]=dict(chosen=[float(x) for x in res[k]],other=[float(x) for x in res[(want,-1)]])
json.dump(tab,open(W+'nodes_tilt.json','w'),indent=1)
# size check: a_in from Kepler, plx from the fit; light centre = (m2/M - f2) a_in
for tic,M1,P in (('291145873',2.309,3.23941),('333127661',1.21,7.8944),('25923921',1.572,14.93839),('309434176',2.23,3.81874),('265613590',None,4.818)):
    if M1 is None: continue
    q=o[tic]; m=r[tic]; f2=m['d2'] if m['d2']<.06 else None
    for x in (.3,.5,.8,1.):
        M=M1*(1+x); a=(M*(P/365.25)**2)**(1/3)*q['plx']; print(tic,'m2/m1',x,'pair size %.3f mas'%a,'light centre share needed %.2f'%(q['A']/a),'mass share %.2f'%(x/(1+x)))
