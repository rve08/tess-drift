"""data of one star for the test: Gaia's single positions, binned eclipse clock, pair's own shape"""
import sys;sys.path.insert(0,'/home/claude/rv/pl')
import json,csv,os,ctypes,numpy as np
from tab import TAB,OUT
D='/home/claude/rv/pl/';tau=2*np.pi;ST=json.load(open(D+'stars.json'));EC=json.load(open(D+'ecl.json'));TIC={str(t['ID']):t for t in json.load(open('/home/claude/rv/cbp/tic.json'))}
AC={r['source_id']:r for r in json.load(open('/home/claude/rv/cbp/nss_acceleration_astro.json'))};OR={r['source_id']:r for r in json.load(open('/home/claude/rv/cbp/nss_two_body_orbit.json'))}
g=lambda x:float(x) if x not in('',None,'null','None') else np.nan
vec=lambda r,n:np.array([g(i.strip()) for i in r[n].strip('()').split(',')])
def gaia(s):
    f=D+f'ep/{s}_EPOCH_ASTROMETRY.csv';a=[]
    if not os.path.exists(f): return None
    for r in csv.DictReader(open(f)):
        if not r['parallax_factor_al'] or not r['obs_time_bary_corr']: continue
        p,e=vec(r,'centroid_pos_al'),vec(r,'centroid_pos_error_al');ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(p+e)
        if ok.sum()<4: continue
        z=np.median(p[ok]);a.append([(np.mean(vec(r,'obs_time_tcb')[ok])+g(r['obs_time_bary_corr']))/86400/1e9-1802.5,z,max(np.median(e[ok]),1.4826*np.median(abs(p[ok]-z)))*1.253/np.sqrt(ok.sum()),np.radians(np.mean(vec(r,'scan_pos_angle')[ok])),g(r['parallax_factor_al'])])
    return np.array(sorted(a)).T if len(a)>15 else None
def kep(M,e):
    M=(M+np.pi)%tau-np.pi;E=M+e*np.sin(M)
    for _ in range(30): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
PG=np.exp(np.linspace(np.log(60),np.log(9000),70));LIB=[(P,e,m) for P in PG for e in(0,.3,.6) for m in np.arange(12)/12*tau]
def basis(a,Pin,own=True):
    t,z,e,th,pf=a;x=t/1000;x=x-x.mean();sn,cs=np.sin(th),np.cos(th);B=[sn,cs,x*sn,x*cs,pf]
    if own: c,s=np.cos(tau*t/Pin),np.sin(tau*t/Pin);B+=[c*sn,c*cs,s*sn,s*cs]
    return np.array(B).T
def noise(a,Pin):
    """extra scatter with which the best of many free orbits leaves chi2 per point 1; outliers off"""
    a=a[:,np.isfinite(a.sum(0))&(a[2]<3)]
    for it in range(3):
        B=np.c_[basis(a,Pin),*(( (a[0]-a[0].mean())/1000)**k*f(a[3]) for k in(2,3) for f in(np.sin,np.cos))];w=1/np.hypot(a[2],.1);r=a[1]-B@np.linalg.lstsq(B*w[:,None],a[1]*w,rcond=None)[0];sd=max(.12,1.4826*np.median(abs(r)));a=a[:,abs(r)<7*sd]
    t,z,e,th,pf=a;sn,cs=np.sin(th),np.cos(th);B=basis(a,Pin);sa=.05
    XY=np.array([(np.cos(E)-ec,np.sqrt(1-ec*ec)*np.sin(E)) for P,ec,m in LIB for E in(kep(tau*t/P+m,ec),)])
    for it in range(4):
        w=1/np.hypot(e,sa);Q=np.linalg.qr(B*w[:,None])[0];y=z*w;y=y-Q@(Q.T@y);F=np.stack([XY[:,0]*sn*w,XY[:,0]*cs*w,XY[:,1]*sn*w,XY[:,1]*cs*w],2);F-=np.einsum('ij,njk->nik',Q,np.einsum('ij,nik->njk',Q,F));U=np.linalg.qr(F)[0];gn=np.sum(np.einsum('nik,i->nk',U,y)**2,1);k=int(np.argmax(gn));rob=(y@y-gn[k])/max(1,len(t)-B.shape[1]-6);md=np.median(e);sa=float(np.sqrt(max(.01**2,rob*(md**2+sa**2)-md**2)))
    return a,sa,float(gn[k]),LIB[k]
def clock(tic):
    """eclipse times per sector and kind; free: start and lap of each kind (so turning and start drop out)"""
    T=[x for x in EC[tic]['times'] if x['e']<.01 and x['d']>0];o=EC[tic];P=o['P']
    dm=[np.median([x['d'] for x in T if x['k']==k] or [0]) for k in(0,1)];T=[x for x in T if .5*dm[x['k']]<x['d']<1.6*dm[x['k']]]
    t=np.array([x['t'] for x in T]);c=np.array([x['c'] for x in T],float);kd=np.array([x['k'] for x in T]);s=np.array([x['s'] for x in T]);e=np.array([x['e'] for x in T]);R=[]
    y=np.empty(len(t))
    for k in(0,1):
        j=kd==k
        if j.sum()<2: y[j]=np.nan;continue
        q=np.polyfit(c[j],t[j],1);r=t[j]-np.polyval(q,c[j])
        y[j]=r*86400
    for k in(0,1):
        for a in np.unique(s[kd==k]):
            j=(kd==k)&(s==a);v=y[j];w=1/np.hypot(e[j]*86400,3)**2;m=np.median(v);ok=abs(v-m)<max(60,5*1.4826*np.median(abs(v-m)));v,w,tt,cc=v[ok],w[ok],t[j][ok],c[j][ok];er=np.sqrt(1/w.sum()*max(1,np.sum(w*(v-np.sum(w*v)/w.sum())**2)/max(1,len(v)-1)))
            R.append((np.sum(w*tt)/w.sum(),np.sum(w*v)/w.sum(),er,k,a,np.sum(w*cc)/w.sum()))
    R=np.array(sorted(R)).T
    return R
def cbasis(R):
    t,y,e,k,s,c=R;c=c-c.mean();B=[(k==0)*1.,(k==1)*1.,(k==0)*c,(k==1)*c];return np.array(B).T
def cnoise(R):
    """error floor: spread between main and second eclipse of one sector around common jumps, at least 5 s"""
    t,y,e,k,s,c=R;B=cbasis(R);u=np.unique(s);fl=5.
    J=np.array([(s==a)*1. for a in u]).T;X=np.c_[B,J];rk=np.linalg.matrix_rank(X)
    for _ in range(8):
        w=1/np.hypot(e,fl);r=y-X@np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];dof=len(y)-rk
        if dof<1: break
        rob=np.sum((r*w)**2)/dof;fl=max(5.,np.sqrt(max(0,rob*(np.median(e)**2+fl**2)-np.median(e)**2)))
    return float(fl),len(y)-rk
def mass(tic):
    t=TIC[tic]
    if t['mass'] and np.isfinite(float(t['mass'])): return float(t['mass']),'catalogue'
    o=ST[tic];pl=g(o['gaia']['parallax']) if g(o['gaia']['parallax'])==g(o['gaia']['parallax']) else float(t['plx']);MG=o['G']+.6+5*np.log10(pl/100)
    return float(np.interp(MG,[-3,-1.3,.2,1.6,2.6,3.6,4.4,4.9],[8,5,2.5,2.,1.6,1.3,1.1,1.])),'from brightness'
def par(tic):
    o=ST[tic]['gaia'];p=g(o['parallax']);b=g(o['tentative_parallax_bias']);s=o['source_id']
    if p==p: return p-(b if b==b else 0),'dr4'
    if s in AC and g(AC[s].get('parallax'))==g(AC[s].get('parallax')): return g(AC[s]['parallax']),'bend table'
    if s in OR and g(OR[s].get('parallax'))==g(OR[s].get('parallax')): return g(OR[s]['parallax']),'orbit table'
    return float(TIC[tic]['plx']),'dr2/3'
def shape(tic):
    """stretch and direction of the pair's own orbit from the place and length of both eclipses"""
    o=EC[tic];P=o['P'];T=o['times'];f=(o['p'][1]-o['p'][0])%1;ec=np.pi/2*(f-.5);
    fw=[]
    for k in(0,1):
        w,G=o[f'shape{k}'];x=np.linspace(0,1,4000);d=1-(1-np.exp(1-np.cosh(np.clip(x/w,-30,30))))**G;fw.append(x[np.argmin(abs(d-.5*d[0]))])
    es=(fw[1]-fw[0])/(fw[1]+fw[0]);e=min(.75,np.hypot(ec,es));return float(e),float(np.arctan2(es,ec)),float(ec),float(es)
if __name__=='__main__':
    for k in TAB:
        s=ST[k]['gaia']['source_id'];a=gaia(s);m,ms=mass(k);p,ps=par(k);e=shape(k);R=clock(k);fl,df=cnoise(R)
        ga='no data yet' if a is None else (lambda q:'n %d noise %.3f mas, free orbit gains %.0f at lap %.0f'%(q[0].shape[1],q[1],q[2],q[3][0]))(noise(a,TAB[k]['P']))
        print(k,'M1 %.2f %s plx %.2f %s e %.3f (cos %.3f sin %.3f) clock %d rows floor %.0f s'%(m,ms,p,ps,e[0],e[2],e[3],R.shape[1],fl),ga,flush=True)
