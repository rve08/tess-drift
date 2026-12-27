"""Gaia rematch: eclipse timing of one star and both tests. Follows RULE_gaia_rematch.md"""
import json,sys,os,pickle,warnings;warnings.filterwarnings('ignore')
from mybend import *
sys.path.insert(0,'/home/claude/work/gm')
import csv as _csv
TT='/home/claude/work/tt/x/transit-trials-main/searches/TTS-0177/data/'
SP={r['tic']:r for r in _csv.DictReader(open(TT+'sample.csv'))}
GD='/home/claude/work/gm/'
LONG=json.load(open(GD+'long.json'));plan=json.load(open(GD+'plan.json'))
INNER={}
for r in json.load(open(GD+'two.json')):
    if r['period'] and float(r['period'])<100:INNER.setdefault(r['tic'],[]).append(float(r['period']))
def period(tic):
    P=float(SP[tic]['P'])
    for g in INNER.get(tic,[]):
        if abs(g/P-2)<.01:return P*2                      # Gaia velocities say the true period is twice the listed one
    return P
def epoch(L,P):
    t=np.concatenate([a[1] for a in L]);y=np.concatenate([a[2] for a in L]);n=600;b=(((t/P)%1)*n).astype(int).clip(0,n-1);m=np.array([np.median(y[b==i]) if (b==i).sum()>4 else np.nan for i in range(n)]);m=np.where(np.isfinite(m),m,np.nanmedian(m));k=np.ones(5)/5;m=np.convolve(np.r_[m[-2:],m,m[:2]],k,'valid')
    i=int(np.argmin(m));N=np.floor(2600/P);return (i+.5)/n*P+np.floor(t.min()/P)*P
def timing(tic,col='PDCSAP_FLUX'):
    P=period(tic);L=M.read(tic,col)
    if not L:return None
    T0=float(cat[tic]['t0_btjd']) if tic in cat and abs(float(cat[tic]['period_d'])/P-1)<1e-3 else epoch(L,P)
    return M.run(tic,col,1,P,T0)
def U(t,P,e,Tp):
    Mx=2*np.pi*(((t-Tp)/P+.5)%1-.5);E=Mx+e*np.sin(Mx)
    for _ in range(60):E-=(E-e*np.sin(E)-Mx)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
def orbfit(S,P,e,Tp):
    t,y,er=S.T;x=(t-2700)/1000;u,v=U(t,P,e,Tp);A=np.c_[np.ones_like(x),x,u,v]
    def f(j,A):
        w=1/np.hypot(er,j);c,*_=np.linalg.lstsq(A*w[:,None],y*w,rcond=None);r=(y-A@c)*w;return c,r@r,w
    lo,hi=0.,3*np.std(y)+1
    if f(0,A)[1]>len(t)-4:
        for _ in range(35):
            m=.5*(lo+hi);lo,hi=(m,hi) if f(m,A)[1]>len(t)-4 else (lo,m)
        j=hi
    else:j=0.
    c,x2,w=f(j,A);l=f(j,A[:,:2])[1];V=np.linalg.pinv((A*w[:,None]).T@(A*w[:,None]))*max(1,x2/max(len(t)-4,1));return dict(gain=l-x2,A=float(np.hypot(c[2],c[3])),w=float(np.degrees(np.arctan2(c[2],c[3]))%360),j=j,c=c,V=V)
ORB=[(r['tic'],r['solution_type'],float(r['period']),float(r['eccentricity'] or 0),float(r['t_periastron'] or 0)+936.875,float(r['arg_periastron']) if r['arg_periastron'] else None,float(r['arg_periastron_error']) if r['arg_periastron_error'] else None,float(r['significance'] or 0),float(r['semi_major_axis'] or 0),float(r['inclination'] or 90),float(r['parallax'] or 0),float(r['period_error'] or 0)) for r in LONG]
def one(tic):
    try:
        o=timing(tic)
        if not o or 'p' not in o:return dict(tic=tic,fail='no eclipses timed')
        m=merged(o);S,D=channels(m);sea=np.r_[0,np.cumsum(np.diff(S[:,0])>200)]
        r=dict(tic=tic,P=o['P'],n=len(S),seasons=int(sea.max()+1),err=float(np.median(S[:,2])),depth=[float(a[2]) for a in o['find']],phase=[float(a[0]) for a in o['find']],S=S,D=D,m=m)
        if len(S)<7 or sea.max()<1:r['fail']='too few sectors or seasons';return r
        j=jitter(S[:,0],S[:,1],S[:,2],3);e=np.hypot(S[:,2],j);z,zz=perm(S[:,0],S[:,1],e,5000,int(tic)%9973);a,ea,_,c=par(S[:,0],S[:,1],e);x=(S[:,0]-2700)/1000;q=np.polyval(c,x);r.update(bend=a,ebend=ea,pbend=(1+np.sum(zz>=z))/5001,swing=float(np.ptp(q-np.polyval(np.polyfit(x,q,1),x))/2),jit=j)
        lo=min(par(np.delete(S[:,0],i),np.delete(S[:,1],i),np.delete(e,i))[2] for i in range(len(S)));r['drop']=bool(lo>np.quantile(zz,.98))
        w=[]
        for i in(0,1):
            if i in m and len(m[i][0])>=7:_,t,y,er=m[i];w.append(par(t,y,np.hypot(er,jitter(t,y,er,3)))[:2])
            else:w.append(None)
        r['ps']=w;r['agree']=None if None in w or w[1][1]>abs(a) else bool(w[0][0]*w[1][0]>0 and abs(w[0][0]-w[1][0])<2.5*np.hypot(w[0][1],w[1][1]))
        o2=timing(tic,'SAP_FLUX');s2=summary(merged(o2));r['sap']=(s2[0],s2[1]);r['sapok']=bool(abs(s2[0]-a)<2.5*np.hypot(s2[1],ea) and s2[0]*a>0)
        g=[];
        for k in ORB:
            if k[0]!=tic:continue
            f=orbfit(S,*k[2:5]);wrong=[orbfit(S,*q[2:5])['gain'] for q in ORB if q[0]!=tic];f.update(type=k[1],Pg=k[2],eg=k[3],Tp=k[4],wg=k[5],ewg=k[6],sig=k[7],a0=k[8],inc=k[9],plx=k[10],ePg=k[11],share=float(np.mean(np.array(wrong)>=f['gain'])));g.append(f)
        r['orb']=g;return r
    except Exception as x:
        import traceback;return dict(tic=tic,fail=repr(x)[:150]+traceback.format_exc()[-300:])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ready=[t for t in plan['need'] if os.path.exists(f'lc/{t}/DONE')];out=pickle.load(open('gtest.pkl','rb')) if os.path.exists('gtest.pkl') else {}
    todo=[t for t in (sys.argv[1:] or ready) if t not in out];print('ready',len(ready),'to do',len(todo),flush=True)
    with ProcessPoolExecutor(2) as ex:
        for i,r in enumerate(ex.map(one,todo)):
            out[r['tic']]=r
            if i%20==19:pickle.dump(out,open('gtest.pkl','wb'));print(i+1,flush=True)
    pickle.dump(out,open('gtest.pkl','wb'));print('done',len(out),'failed',[(r['tic'],r['fail'][:60]) for r in out.values() if 'fail' in r][:12])
