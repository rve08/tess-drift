# One gravity model for eclipse times, tilts and Gaia positions. D = chi2(all) - chi2(times + tilts alone) - chi2(positions alone, free orbit)
import sys,json,time,pickle,glob;sys.path.insert(0,'code')
from tb_mc import *
import ap
from scipy.optimize import least_squares
PR={260502102:{"m1":(.79,.06),"m2":(.76,.06),"h":(.08,.03)},141685465:{"m1":(1.15,.1),"m2":(.67,.06)},373915220:{"m1":(1.2,.15),"m2":(.75,.12)}}
SID={260502102:'5482799600458794624',141685465:'5265856885329446400',373915220:'4658630187093313664'}
def outer(p,t0=2600.):
    Po=np.exp(p[5]);e=np.hypot(p[6],p[7]);w=np.arctan2(p[6],p[7]);M=p[8]-w;return Po,e,t0-M/2/np.pi*Po,w,np.radians(p[9])
class TBP(TB3):
    """adds the positions: size and direction on the sky are solved linearly; mir=-1 uses 180-i"""
    pos=None;mir=1
    def rpos(s,p):
        P,e,Tp,w,i=outer(p);i=i if s.mir>0 else np.pi-i;X,Y=ap.kep(s.pos.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);H=s.pos.pr(np.c_[u*s.pos.c+v*s.pos.s,-v*s.pos.c+u*s.pos.s]);q=np.linalg.lstsq(H,s.pos.y,rcond=None)[0];return (s.pos.y-H@q)[s.pos.keep]
    def res3(s,p):return np.r_[s.res2(p),np.clip(s.rpos(p),-1e3,1e3)]
    def fit3(s,p,inner,nfev=36):
        s.inner=list(inner);r=None
        for k in range(3):
            r=least_squares(s.res3,np.clip(p,s.lo2+1e-6,s.hi2-1e-6),bounds=(s.lo2,s.hi2),x_scale=s.xs2*np.array([1,1,1,1,1,.1,.1,.1,.1,.1,.3]),max_nfev=nfev//3,diff_step=1e-6);s.res2(r.x);s.inner=list(s.last);p=r.x
        return r
def alone(pos,seeds):
    """positions alone: best free orbit (P, e, Tp free, 4 linear numbers), started from a grid and from the given seeds"""
    f=lambda q:pos_res(pos,q);B=None
    for P in np.geomspace(700,20000,14):
        for e in(.1,.5):
            for k in range(6):seeds=seeds+[(np.log(P),e,(1000+k*P/6)/P)]
    for q in seeds:
        c=pos.free(np.exp(q[0]),q[1],q[2]*np.exp(q[0]))[0]
        B=(B or [])+[(c,q)]
    B.sort(key=lambda b:b[0]);best=None
    for c,q in B[:14]:
        try:r=least_squares(f,q,bounds=([np.log(300),0,-50],[np.log(60000),.95,50]),x_scale=[.05,.05,.02],max_nfev=80)
        except Exception:continue
        if best is None or r.cost<best.cost:best=r
    return 2*best.cost,(np.exp(best.x[0]),best.x[1],best.x[2]*np.exp(best.x[0]))
def pos_res(pos,q):
    P=np.exp(q[0]);X,Y=ap.kep(pos.t,P,q[1],q[2]*P);H=pos.pr(np.c_[X*pos.c,X*pos.s,Y*pos.c,Y*pos.s]);z=np.linalg.lstsq(H,pos.y,rcond=None)[0];return (pos.y-H@z)[pos.keep]
def joint(S,pos,draws,inn,nstart=6,verbose=False):
    """best shared fit over starts taken from the gravity draws that suit the positions best, for i and its mirror"""
    S.pos=pos;out=[]
    for mir in(1,-1):
        S.mir=mir;c=np.array([(S.rpos(p)**2).sum() for p in draws]);o=np.argsort(c);pick=[o[0]]
        for k in o[1:]:
            if len(pick)>=nstart:break
            if all(np.abs((draws[k]-draws[j])/S.xs2).max()>.5 for j in pick):pick.append(k)
        for k in pick:
            r=S.fit3(draws[k],inn[k]);out.append((2*r.cost,mir,r.x,list(S.inner)))
            if verbose:print('   mirror' if mir<0 else '   direct','start %.0f -> %.1f'%(c[k],2*r.cost),'mutual %.1f'%imut(S.i0+r.x[4],r.x[9],r.x[10]),'Po %.0f'%np.exp(r.x[5]),flush=True)
    out.sort(key=lambda b:b[0]);return out
def grav_only(S,draws,inn,L,n=4):
    b=None
    for k in np.argsort(-L)[:n]:
        r=S.fit2(draws[k],inn[k],36)
        if b is None or 2*r.cost<b[0]:b=(2*r.cost,r.x,list(S.inner))
    return b
