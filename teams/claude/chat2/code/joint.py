# one shared outer orbit for eclipse times and Gaia velocities (second chat's own code)
# ratio s = (outer velocity seen by Gaia) / (velocity of the pair implied by the eclipse delays). +1: Gaia sees the pair. negative: Gaia sees the third star.
import sys,json,csv,collections,numpy as np
from scipy.optimize import least_squares
sys.argv=['x','ours','/tmp/none.json'] if len(sys.argv)<2 or sys.argv[0].endswith('joint.py') is False else [sys.argv[0],'ours','/tmp/none.json']+sys.argv[1:]
_src=open('/home/claude/rv/tools2/search.py').read().split("J=2.0")[0]
exec(_src)
C=299792.458;T2=2*np.pi
def E_(M,e):
    E=M+e*np.sin(M)
    for _ in range(40):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def times(tic,team):
    o=[]
    for f in(f'teams/{team}/times.csv',f'teams/{team}/times_extended.csv'):
        for r in rd(U+f):
            if r['tic']==tic:o.append((float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds']),r['type']=='s'))
    return np.array(o,float)
def geom(t,P,e,tp):
    E=E_((T2*(t-tp)/P)%T2,e);c,s=np.cos(E),np.sin(E);q=np.sqrt(1-e*e);ed=T2/P/(1-e*c)
    return q*s,c-e,q*c*ed,-s*ed     # delay = K*(cosw*[0] + sinw*[1]); rate: cosw*[2]+sinw*[3]   (K in s, rate in s/day)
def solve(p,T,R,nh,m2,jt,jv,full=False,tie=True):
    P,e,tp=p;t,y,s,sec=T.T;w=1/np.hypot(s,jt);x=(t-2600)/1000;a,b,_,_=geom(t,P,e,tp)
    cols=[np.ones_like(t)*(sec<1),x]+([sec] if sec.sum()>2 else [])+[a,b]
    X=np.c_[tuple(cols)]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];r1=y*w-X@q;al,be=q[-2],q[-1]
    tv,v,ev,ph=R.T;wv=1/np.hypot(ev,jv);_,_,da,db=geom(tv,P,e,tp);H=[np.ones_like(tv)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)]
    vp=(al*da+be*db)/86400*C
    Y=np.c_[tuple(H)+((vp,) if tie else (da,db))]*wv[:,None];q2=np.linalg.lstsq(Y,v*wv,rcond=None)[0];r2=v*wv-Y@q2
    if full: return r1,r2,al,be,q2,vp
    return np.r_[r1,r2]
def fit(tic,team,grid,nh,mult=1,jt=8.,jv=2.,verbose=True):
    T=times(tic,team);a=np.array(sorted(V[tic]));t0,P0=EP[tic];R=np.c_[a,((a[:,0]-t0)/(P0*mult))%1]
    best=[]
    for P in grid:
        for e in(.05,.3,.6):
            for k in range(6):
                try:s=least_squares(solve,[P,e,2000+k*P/6],args=(T,R,nh,mult,jt,jv),bounds=([P*.8,0,-1e5],[P*1.25,.93,1e5]),x_scale=[P*.02,.1,P*.1],max_nfev=80)
                except Exception: continue
                best.append((2*s.cost,*s.x))
    best.sort();c,P,e,tp=best[0];r1,r2,al,be,q2,vp=solve((P,e,tp),T,R,nh,mult,jt,jv,True)
    # reference: no outer orbit in velocities; line only in times
    t,y,s,sec=T.T;w=1/np.hypot(s,jt);x=(t-2600)/1000;X=np.c_[tuple([np.ones_like(t)*(sec<1),x]+([sec] if sec.sum()>2 else []))]*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];l0=((y*w-X@q)**2).sum()
    tv,v,ev,ph=R.T;wv=1/np.hypot(ev,jv);H=np.c_[tuple([np.ones_like(tv)]+[f(T2*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)])]*wv[:,None];q=np.linalg.lstsq(H,v*wv,rcond=None)[0];v0=((v*wv-H@q)**2).sum()
    K=np.hypot(al,be);riv=[b for b in best if abs(b[1]/P-1)>.08];Y=np.c_[H,vp*wv];cov=np.linalg.inv(Y.T@Y);sc=max(1,(r2**2).sum()/max(1,len(v)-Y.shape[1]));es=np.sqrt(cov[-1,-1]*sc)
    f=(K/499.0048)**3/(P/365.25)**2
    out=dict(tic=tic,team=team,P=P,e=e,tp=tp,A=K,w=np.degrees(np.arctan2(be,al))%360,ratio=q2[-1],eratio=es,chiT0=l0,chiT=(r1**2).sum(),nT=len(t),chiV0=v0,chiV=(r2**2).sum(),nV=len(v),fm=f,rivP=riv[0][1] if riv else 0,rivc=riv[0][0]-c if riv else 0)
    if verbose: print('%s %-8s P %.1f e %.2f A %.0f s w %.0f | ratio %.2f +- %.2f | times chi2 %.0f -> %.0f (n %d) | velocities %.1f -> %.1f (n %d) | f(m) %.3f | rival P %.0f dchi %.1f'%(tic,team,P,e,K,out['w'],q2[-1],es,l0,out['chiT'],len(t),v0,out['chiV'],len(v),f,out['rivP'],out['rivc']),flush=True)
    return out
if __name__=='__main__':
    for tic,grid,nh,m in(('32000625',(700,750,800),1,1),('141685465',(1800,2300,2900,3400),1,1),('198076334',(2200,3000,3500,4500),0,1),('201293780',(2500,3500,5000,8000),0,1),('229808144',(2500,3500,5000,8000),1,1),('278861826',(2200,2750,3300),0,1),('30313682',(2700,3300,4200),2,1),('268404844',(2200,2800,3600,5000),1,1),('396486931',(560,582,600),1,1)):
        for team in('claude','gpt'):
            try: fit(tic,team,grid,nh,m)
            except Exception as x: print(tic,team,repr(x)[:120])
