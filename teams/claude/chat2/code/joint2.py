# one outer orbit for eclipse times (pair) and Gaia velocities (third star or pair): free ratio
import numpy as np,json,sys
sys.path.insert(0,'/home/claude/rv/et');from rvonly import load,E_
from scipy.optimize import least_squares
T2=2*np.pi;C=299792.458
def geom(t,P,e,tp):
    E=E_((T2*(t-tp)/P)%T2,e);c,s=np.cos(E),np.sin(E);q=np.sqrt(1-e*e);ed=T2/P/(1-e*c);return q*s,c-e,q*c*ed,-s*ed
class J:
    def __init__(S,tic,js=.5,jt=20.,which='both'):
        R=[r for r in json.load(open(f'/home/claude/rv/et/{tic}.json')) if r['err']*86400<300];S.tt=np.array([r['t'] for r in R]);S.E=np.array([r['E'] for r in R]);S.oc=np.array([r['oc'] for r in R]);S.ty=np.array([r['type'] for r in R]);S.se=np.array([r['sector'] for r in R]);S.we=1/np.hypot([r['err']*86400 for r in R],jt)
        S.t,S.y,s=load(tic);S.w=1/np.hypot(s,js);S.which=which
    def lin(S,P,e,tp):
        # timing: [1(type1),1(type2),slope, a, b]   (delay = al*a+be*b)
        a,b,_,_=geom(S.tt,P,e,tp);Xt=np.c_[S.ty==1,S.ty==2,(S.tt-2500)/1000,a,b].astype(float);_,_,da,db=geom(S.t,P,e,tp);return Xt,da*C/86400,db*C/86400
    def cost(S,p,full=False):
        P,e,tp,om=p;Xt,da,db=S.lin(P,e,tp)
        # direction fixed by om: delay = A*(cos(om)*a+sin(om)*b), velocity = gamma + r*A*(cos*da+sin*db)
        x=np.cos(om)*Xt[:,3]+np.sin(om)*Xt[:,4];v=np.cos(om)*da+np.sin(om)*db
        X=np.c_[Xt[:,:3],x]*S.we[:,None];q=np.linalg.lstsq(X,S.oc*S.we,rcond=None)[0];r1=S.oc*S.we-X@q
        V=np.c_[np.ones_like(v),v]*S.w[:,None];g=np.linalg.lstsq(V,S.y*S.w,rcond=None)[0];r2=S.y*S.w-V@g
        r=np.r_[r1,r2] if S.which=='both' else (r1 if S.which=='t' else r2)
        return (r,q,g,(r1**2).sum(),(r2**2).sum()) if full else r
def scan(j,Ps,es=(.05,.3,.6),n=6):
    out=[]
    for P in Ps:
        b=None
        for e in es:
            for k in range(n):
                for o in(0.,2.1,4.2):
                    try:r=least_squares(lambda q:j.cost((P,*q)),[e,2500+k*P/n,o],bounds=([0,-1e5,-20],[.95,1e5,20]),x_scale=[.1,P*.05,.3],max_nfev=60)
                    except Exception:continue
                    if b is None or r.cost<b[0]:b=(r.cost,r.x)
        r,q,g,c1,c2=j.cost((P,*b[1]),True);A=q[3];out.append((2*b[0],P,b[1][0],b[1][1]%P,np.degrees(b[1][2]+(np.pi if A<0 else 0))%360,abs(A),g[1]/A,c1,c2,g[0]))
    return out
if __name__=='__main__':
    tic=sys.argv[1]
    for which in('t','v','both'):
        j=J(tic,which=which);print(which,'n eclipses',len(j.tt),'velocities',len(j.t))
        for o in scan(j,np.geomspace(1700,9000,18)): print('  chi2 %.1f P %.0f e %.2f tp %.0f om %.0f A %.0f s ratio %.2f | timing %.1f vel %.1f gamma %.1f'%o)
