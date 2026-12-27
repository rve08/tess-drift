# Transit Trials timing orbits against Gaia velocities (rule: RULE_public_list.md)
import json,csv,os,sys,numpy as np,collections
from scipy.optimize import least_squares
os.chdir('/home/claude/rv/pub');C=299792.458;T2=2*np.pi;U='/mnt/user-data/uploads/tess-drift/'
rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
# sector mid-times from our own timing tables
D=collections.defaultdict(list)
for f in('times.csv','times_extended.csv'):
    for r in rd(U+'teams/deepseek/'+f): D[int(r['sector'])].append(float(r['time_btjd']))
SM={k:np.median(v) for k,v in D.items()};xs=sorted(SM);print('sectors with known time',len(xs),xs[0],xs[-1])
def smid(s): return SM[s] if s in SM else float(np.interp(s,xs,[SM[x] for x in xs]))
L=[r for r in json.load(open('list.json')) if not r['ours']];SEC={}
for k in('0060','0074','0090'):
    base=f'/home/claude/rv/tt/searches/TTS-{k}/data/'
    for r in rd(base+'targets.csv'):
        t=str(int(float(r['TIC'])));s=(r.get('fp_sectors') or r.get('Sectors') or '').replace('"','').split(',');SEC[t]=sorted({int(x) for x in s if x.strip().isdigit()})
    if os.path.exists(base+'fetch_status.json'):
        for t,v in json.load(open(base+'fetch_status.json')).items():
            q=v.get('sectors') if isinstance(v,dict) else None
            if q: SEC[t]=sorted(int(x) for x in q)
def E_(M,e):
    E=M+e*np.sin(M)
    for _ in range(40):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def geom(t,P,e,tp):
    E=E_((T2*(t-tp)/P)%T2,e);c,s=np.cos(E),np.sin(E);q=np.sqrt(1-e*e);ed=T2/P/(1-e*c);return q*s,c-e,q*c*ed,-s*ed
def clusters(t):
    c=[0]
    for i in range(1,len(t)): c.append(c[-1]+(t[i]-t[i-1]>.5))
    return np.array(c)
def family(r):
    P,e,tp,w,A=r['P2'],min(r['e'],.93),r['tp'],r['w'],r['A_min']*60;ts=np.array([smid(s)+d for s in SEC[r['tic']] for d in(-7.,7.)])
    if len(ts)<6: return None
    a,b,_,_=geom(ts,P,e,tp);y=A*(np.cos(w)*a+np.sin(w)*b);sig=.07*max(A,1);X0=np.c_[np.ones_like(ts),(ts-2600)/1000]
    def sol(p,full=False):
        a,b,_,_=geom(ts,p[0],p[1],p[2]);X=np.c_[X0,a,b];q,*_=np.linalg.lstsq(X,y,rcond=None);rr=(y-X@q)/sig;return (rr,q[-2],q[-1]) if full else rr
    F=[(0.,P,e,tp,A*np.cos(w),A*np.sin(w))];span=np.ptp(ts)
    grid=np.unique(np.r_[P*np.linspace(.85,1.18,23),np.geomspace(max(P*.6,60),max(P*2.2,span*2.5),18)])
    for Pp in grid:
        for ep in(0.,.15,.3,.45,.6,.75,.87):
            best=None
            for k in range(6):
                try:s=least_squares(lambda q:sol((Pp,ep,q[0])),[tp+(k-3)*Pp/6],x_scale=[Pp*.05],max_nfev=25)
                except Exception:continue
                if best is None or s.cost<best.cost:best=s
            if best is not None and 2*best.cost<9:
                rr,al,be=sol((Pp,ep,best.x[0]),True)
                if np.hypot(al,be)<20*A: F.append((2*best.cost,Pp,ep,best.x[0],al,be))
    return F
def H(ph,nh):return np.column_stack([np.ones_like(ph)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)])
def rvdata(r):
    f=f"ep/{r['tic']}.csv"
    if not os.path.exists(f): return None
    a=[(float(x['obs_time_rv'])-1802.5,float(x['radial_velocity']),float(x['radial_velocity_error'])) for x in rd(f) if x['rv_validity_flag'].lower()=='true' and x['radial_velocity'] not in('','NaN','null') and x['radial_velocity_error'] not in('','NaN','null')]
    a=np.array(sorted(a))
    if len(a)<10: return None
    t,y,e=a.T;w=1/np.hypot(e,2.);n=len(t);P=float(r['Pin']);t0=float(r['t0']);best=[]
    for m in(.5,1,2):
        for nh in range(4):
            k=1+2*nh
            if k>n/3 or (nh==0 and m!=1): continue
            ph=((t-t0)/(P*m))%1;X=H(ph,nh)*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];c=((y*w-X@q)**2).sum();best.append((n*np.log(c/n+1e-9)+(k+(m!=1))*np.log(n),m,nh,c,np.hypot(q[1],q[2]) if nh else 0))
    _,m,nh,c,K=min(best);ph=((t-t0)/(P*m))%1;Q=np.linalg.qr(H(ph,nh)*w[:,None])[0];z=y*w;z=z-Q@(Q.T@z);return dict(t=t,w=w,z=z,Q=Q,nh=nh,K=K,mult=m,n=n,cl=clusters(t),y=y)
rng=np.random.default_rng(3)
def test(F,R,ns=3000):
    t,w,z,Q,cl=R['t'],R['w'],R['z'],R['Q'],R['cl'];B=[]
    for c,P,e,tp,al,be in F:
        _,_,da,db=geom(t,P,e,tp);b=(al*da+be*db)/86400*C*w;B.append(b-Q@(Q.T@b))
    B=np.array(B);nb=(B**2).sum(1)+1e-9;fc=np.array([f[0] for f in F]);g=(B@z)**2/nb;zz=z@z;i=(fc-g).argmin();s=(B[i]@z)/nb[i];c1=zz-g[i];dof=max(1,len(z)-Q.shape[1]-1);es=np.sqrt(max(1,c1/dof)/nb[i])
    one=((z[None,:]-B)**2).sum(1)+fc;j=one.argmin()
    m=np.array([z[cl==c].mean() for c in range(cl.max()+1)]);d=z-m[cl];st=g[i]/(c1+1e-9);cnt=0
    for _ in range(ns):
        u=rng.permutation(m)[cl]+d;u=u-Q@(Q.T@u);gg=((B@u)**2/nb).max()
        if gg/(u@u-gg+1e-9)>=st: cnt+=1
    return dict(ratio=s,err=es,c0=zz,c1=c1,p=(cnt+1)/(ns+1),P=F[i][1],e=F[i][2],one=one[j],oneP=F[j][1],onee=F[j][2],fam=len(F))
ok=lambda x:x['p']<=.002 and ((abs(x['ratio']-1)<2*x['err'] and x['err']<.45) or x['ratio']+2*x['err']<0)
if __name__=='__main__':
    RV={r['tic']:rvdata(r) for r in L};RV={k:v for k,v in RV.items() if v};FAM={};out=[];print('stars with >=10 valid velocities',len(RV),flush=True)
    for r in L:
        if r['tic'] not in RV: continue
        F=family(r)
        if not F: print(r['tic'],'too few sectors');continue
        FAM[r['tic']]=F;x=test(F,RV[r['tic']]);R=RV[r['tic']];x.update(tic=r['tic'],src=r['src'],P2=r['P2'],A=r['A_min']*60,covered=r['P2_covered'],n=R['n'],nh=R['nh'],K=R['K'],mult=R['mult'],G=r.get('phot_g_mean_mag'),ruwe=r.get('ruwe'),sid=r['sid'],Pin=r['Pin']);x['pass']=bool(ok(x));x['contra']=bool(R['nh']>0 and R['K']>5 and x['one']-x['c1']>25);out.append(x)
    json.dump(out,open('result.json','w'),indent=0)
    for x in sorted(out,key=lambda x:x['p']): print('%10s %s P2 %6.0f %s A %5.0f s | n %2d Kin %5.1f nh%d x%g | ratio %7.2f +- %5.2f chi2 %.1f -> %.1f p %.4f at P %.0f e %.2f | ratio=1: %.1f at P %.0f (family %d) %s %s'%(x['tic'],x['src'][-4:],x['P2'],'cov' if x['covered'] else 'unc',x['A'],x['n'],x['K'],x['nh'],x['mult'],x['ratio'],x['err'],x['c0'],x['c1'],x['p'],x['P'],x['e'],x['one'],x['oneP'],x['fam'],'PASS' if x['pass'] else '','CONTRADICTED' if x['contra'] else ''))
    # control
    n=k=k1=0;keys=list(RV)
    for t,F in FAM.items():
        for o in rng.choice([q for q in keys if q!=t],min(40,len(keys)-1),replace=False):
            y=test(F,RV[o],600);n+=1
            if y['p']<=.002 and ok(y): k+=1;k1+=y['ratio']>0
    print('CONTROL wrong-star trials',n,'pass',k,'with ratio +1',k1);json.dump(dict(n=n,k=k,k1=k1),open('control.json','w'))
