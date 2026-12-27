import json,csv,os,sys,numpy as np
sys.path.insert(0,'/home/claude/rv/sl');import sl;from sl import shape,tau,S as Star
D='/home/claude/rv/nh/';KI=['EPOCH_ASTROMETRY','EPOCH_PHOTOMETRY','EPOCH_PARAMETERS_RVS_SINGLE'];pa=lambda s,k:f'{D}ep/{s}_{k}.csv'
C=json.load(open(D+'list.json'));CT=json.load(open(D+'ctl.json'));C2=json.load(open(D+'list2.json'));CT2=json.load(open(D+'ctl2.json'));C2B=json.load(open(D+'list2b.json'));M={c['gaia_dr4']:c for c in C2+CT2+C2B+C+CT}
g=lambda x:float(x) if x not in('',None,'null') else np.nan
def vec(r,n): return np.array([g(i.strip()) for i in r[n].strip('()').split(',')])
def rd(s,k): return list(csv.DictReader(open(pa(s,k))))
def extract(s):
    """positions matched with brightness, and valid speeds (same cuts as in the slide search)"""
    ph={r['transit_id']:r for r in rd(s,KI[1]) if r['g_mag'] and r['g_obs_time']};a=[]
    for r in rd(s,KI[0]):
        v=ph.get(r['transit_id'])
        if v is None or not r['parallax_factor_al'] or not r['obs_time_bary_corr']: continue
        p,e=vec(r,'centroid_pos_al'),vec(r,'centroid_pos_error_al');ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(p+e)
        if ok.sum()<4: continue
        t=(np.mean(vec(r,'obs_time_tcb')[ok])+g(r['obs_time_bary_corr']))/86400/1e9
        if abs(t-g(v['g_obs_time']))>.005: continue
        z=np.median(p[ok]);sg=max(np.median(e[ok]),1.4826*np.median(abs(p[ok]-z)))*1.253/np.sqrt(ok.sum());a.append([t,z,sg,np.radians(np.mean(vec(r,'scan_pos_angle')[ok])),g(r['parallax_factor_al']),g(v['g_mag']),g(v['bp_mag'])-g(v['rp_mag']),int(r['blended']=='true' or r['multipeak']=='true'),np.median(vec(r,'colour_factor_al')[ok])])
    b=[[g(r[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for r in rd(s,KI[2]) if r['rv_validity_flag']=='true'];b=[x for x in b if np.all(np.isfinite(x)) and x[2]>0]
    return np.array(sorted(a)).T,np.array(sorted(b)).T
PG=np.exp(np.linspace(np.log(200),np.log(12000),40));LIB=[(P,e,m) for P in PG for e in(0,.3,.6,.8) for m in np.arange(16)/16*tau]
def library(t): 
    X=[shape(t,P,e,0.,m) for P,e,m in LIB];Y=[shape(t,P,e,np.pi/2,m)[2] for P,e,m in LIB]
    return np.array([[x[0],x[1]] for x in X]),np.array([x[2] for x in X]),np.array(Y)
def positions(a):
    a=a[:,np.isfinite(a[:6].sum(0))&(a[2]<3)]
    for _ in range(3):
        x=(a[0]-2600)/1000;sn,cs=np.sin(a[3]),np.cos(a[3]);X=np.c_[sn,cs,x*sn,x*cs,a[4]];r=a[1]-X@np.linalg.lstsq(X,a[1],rcond=None)[0];sd=max(.15,1.4826*np.median(abs(r-np.median(r))));a=a[:,abs(r-np.median(r))<8*sd]
    t,y,e,th,pf,G=a[:6];dn=10**(.4*(G-np.percentile(G,10)))-1;x=(t-2600)/1000;sn,cs=np.sin(th),np.cos(th);B=np.c_[sn,cs,x*sn,x*cs,pf,sn*dn,cs*dn]
    XY,_,_=library(t);sa=.05
    for it in range(3):
        w=1/np.hypot(e,sa);Q=np.linalg.qr(B*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);n=len(LIB);F=np.empty((n,len(t),4));F[:,:,0]=XY[:,0]*sn*w;F[:,:,1]=XY[:,0]*cs*w;F[:,:,2]=XY[:,1]*sn*w;F[:,:,3]=XY[:,1]*cs*w
        F-=np.einsum('ij,njk->nik',Q,np.einsum('ij,nik->njk',Q,F));U=np.linalg.qr(F)[0];gn=np.sum(np.einsum('nik,i->nk',U,z)**2,1);chi=z@z-gn;best=chi.min();rob=best/max(1,len(t)-13)
        md=np.median(e);sa=max(.02,np.sqrt(max(0,rob*(md**2+sa**2)-md**2)))
    return chi/max(1,rob),z@z/max(1,rob),sa,len(t)
def speeds(b,Pin):
    t,y,e=b;z=tau*(t-2600)/Pin;R=np.c_[np.ones(len(t)),np.sin(z),np.cos(z)]
    if len(t)>=16: R=np.c_[R,np.sin(2*z),np.cos(2*z)]
    _,V1,V2=library(t);return t,y,e,R,V1,V2
def joint(chiP,b,Pin,n=1000,seed=1):
    t,y,e,R,V1,V2=speeds(b,Pin);q=chiP-chiP.min();sr=1.
    for it in range(4):
        w=1/np.hypot(e,sr);Q=np.linalg.qr(R*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);A,B=V1*w,V2*w;A=A-(A@Q)@Q.T;B=B-(B@Q)@Q.T;na=np.linalg.norm(A,axis=1);A/=np.maximum(na,1e-9)[:,None];B=B-np.sum(A*B,1)[:,None]*A;nb=np.linalg.norm(B,axis=1);B/=np.maximum(nb,1e-9)[:,None]
        gn=(A@z)**2+(B@z)**2;k=int(np.argmax(gn-q));left=(z@z-gn[k]);rob=left/max(1,len(t)-R.shape[1]-3);md=np.median(e)
        # robust: scatter per visit after the best orbit
        sr=max(.3,np.sqrt(max(0,rob*(md**2+sr**2)-md**2)))
    sc=gn[k]-q[k];rng=np.random.default_rng(seed);res=z/w;nul=np.empty(n)
    for s in range(0,n,100):
        m=min(100,n-s);Z=np.array([res[rng.permutation(len(t))] for _ in range(m)]).T*w[:,None];Z=Z-Q@(Q.T@Z);nul[s:s+m]=((A@Z)**2+(B@Z)**2-q[:,None]).max(0)
    X=np.c_[R,V1[k],V2[k]];c=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];slow=X[:,-2:]@c[-2:];rms=1.4826*np.median(abs(y-X@c-np.median(y-X@c)))
    top=[];
    for i in np.argsort(-(gn-q)):
        if all(abs(np.log(LIB[i][0]/LIB[j][0]))>.2 for j in top): top.append(int(i))
        if len(top)==4: break
    return dict(score=float(sc),p=float((1+np.sum(nul>=sc))/(n+1)),lap=float(LIB[k][0]),e=float(LIB[k][1]),qP=float(q[k]),swing=float(np.ptp(slow)/2),rms=float(rms),sr=float(sr),n=len(t),inner=float(np.hypot(*c[1:3])),top=top)
def one(s):
    try:
        a,b=extract(s)
        if a.size==0 or a.shape[1]<20 or b.size==0 or b.shape[1]<12: return dict(gaia_dr4=s,fail='too few visits %d %d'%(a.shape[1] if a.size else 0,b.shape[1] if b.size else 0))
        chi,c0,sa,n=positions(a);np.savez(D+f'ep/{s}.npz',a=a,b=b,chi=chi);r=joint(chi,b,M[s]['P_in']);r.update(gaia_dr4=s,npos=n,sa=float(sa),gainP=float(c0-chi.min()));return r
    except Exception as x: return dict(gaia_dr4=s,fail=repr(x)[:200])
def extract2(s,phot=False):
    """without brightness: positions from the astrometry file alone"""
    if phot: return extract(s)
    a=[]
    for r in rd(s,KI[0]):
        if not r['parallax_factor_al'] or not r['obs_time_bary_corr']: continue
        p,e=vec(r,'centroid_pos_al'),vec(r,'centroid_pos_error_al');ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(p+e)
        if ok.sum()<4: continue
        t=(np.mean(vec(r,'obs_time_tcb')[ok])+g(r['obs_time_bary_corr']))/86400/1e9;z=np.median(p[ok]);sg=max(np.median(e[ok]),1.4826*np.median(abs(p[ok]-z)))*1.253/np.sqrt(ok.sum());a.append([t,z,sg,np.radians(np.mean(vec(r,'scan_pos_angle')[ok])),g(r['parallax_factor_al']),0.,0.,int(r['blended']=='true' or r['multipeak']=='true'),0.])
    b=[[g(r[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for r in rd(s,KI[2]) if r['rv_validity_flag']=='true'];b=[x for x in b if np.all(np.isfinite(x)) and x[2]>0]
    return np.array(sorted(a)).T,np.array(sorted(b)).T
def gains(b,Pin,sr):
    t,y,e,R,V1,V2=speeds(b,Pin);w=1/np.hypot(e,sr);Q=np.linalg.qr(R*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);A,B=V1*w,V2*w;A=A-(A@Q)@Q.T;B=B-(B@Q)@Q.T;A/=np.maximum(np.linalg.norm(A,axis=1),1e-9)[:,None];B=B-np.sum(A*B,1)[:,None]*A;B/=np.maximum(np.linalg.norm(B,axis=1),1e-9)[:,None];return (A@z)**2+(B@z)**2
def first(s):
    try:
        a,b=extract2(s)
        if a.size==0 or a.shape[1]<20 or b.size==0 or b.shape[1]<12: return dict(gaia_dr4=s,fail='too few visits %d %d'%(a.shape[1] if a.size else 0,b.shape[1] if b.size else 0))
        chi,c0,sa,n=positions(a);r=joint(chi,b,M[s]['P_in']);gn=gains(b,M[s]['P_in'],r['sr']);np.savez(D+f'ep/{s}_1.npz',b=b,chi=chi,gn=gn);r.update(gaia_dr4=s,npos=n,sa=float(sa),gainP=float(c0-chi.min()),cost=float(gn.max()-(gn-(chi-chi.min())).max()));return r
    except Exception as x: return dict(gaia_dr4=s,fail=repr(x)[:200])

def sieve(s):
    """step 0: slow orbit on the speeds alone"""
    try:
        b=[[g(r[k]) for k in('obs_time_rv','radial_velocity','radial_velocity_error')] for r in rd(s,KI[2]) if r['rv_validity_flag']=='true'];b=np.array(sorted(x for x in b if np.all(np.isfinite(x)) and x[2]>0)).T
        if b.size==0 or b.shape[1]<14: return dict(gaia_dr4=s,fail='too few visits')
        r=joint(np.zeros(len(LIB)),b,M[s]['P_in']);r.update(gaia_dr4=s);return r
    except Exception as x: return dict(gaia_dr4=s,fail=repr(x)[:200])
