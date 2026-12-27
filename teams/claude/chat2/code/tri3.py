# one orbit for three data sets: eclipse times (pair), velocities (bright star), positions (all light)
import sys,json,numpy as np;sys.path.insert(0,'/home/claude/rv/et')
from joint2 import J,geom,C;from rvonly import E_;import posfit
T2=2*np.pi
class M:
    def __init__(S,tic,sid,jt=35.,js=.9,jp=.28,sets='tvp'):
        S.j=J(tic,js=js,jt=jt);V=posfit.load(f'/home/claude/rv/et/astro/{sid}_EPOCH_ASTROMETRY.csv');S.pt,S.psi,S.pf,S.pw,pe=np.array([v[:5] for v in V]).T;S.ps=1/np.hypot(pe,jp);S.sets=sets
        s,c=np.sin(S.psi),np.cos(S.psi);y=(S.pt-1200)/365.25;S.s,S.c=s,c;S.B=np.c_[s,c,S.pf,y*s,y*c]
    def parts(S,p):
        P,e,tp,w,O=p;j=S.j;wp=w+np.pi
        a,b,_,_=geom(j.tt,P,e,tp);Xt=np.c_[j.ty==1,j.ty==2,(j.tt-2500)/1000,np.cos(wp)*a+np.sin(wp)*b].astype(float);qt=np.linalg.lstsq(Xt*j.we[:,None],j.oc*j.we,rcond=None)[0];rt=(j.oc-Xt@qt)*j.we
        _,_,da,db=geom(j.t,P,e,tp);v=(np.cos(w)*da+np.sin(w)*db)*C/86400;Xv=np.c_[np.ones_like(v),v];qv=np.linalg.lstsq(Xv*j.w[:,None],j.y*j.w,rcond=None)[0];rv=(j.y-Xv@qv)*j.w
        E=E_((T2*(S.pt-tp)/P)%T2,e);x=np.cos(E)-e;z=np.sqrt(1-e*e)*np.sin(E);u=x*np.cos(w)+z*np.sin(0)-z*np.sin(w) if 0 else x*np.cos(w)-z*np.sin(w);vv=x*np.sin(w)+z*np.cos(w)
        Xp=np.c_[S.B,u*(S.c*np.cos(O)+S.s*np.sin(O)),vv*(-S.c*np.sin(O)+S.s*np.cos(O))];qp=np.linalg.lstsq(Xp*S.ps[:,None],S.pw*S.ps,rcond=None)[0];rp=(S.pw-Xp@qp)*S.ps
        return rt,rv,rp,qt,qv,qp
    def c2(S,p):
        if not(100<p[0]<30000 and 0<=p[1]<.95): return 1e9
        rt,rv,rp,qt,qv,qp=S.parts(p)
        if qt[3]<0 or qv[1]<0: return 1e9
        return sum((r**2).sum() for k,r in zip('tvp',(rt,rv,rp)) if k in S.sets)
    def derived(S,p):
        rt,rv,rp,qt,qv,qp=S.parts(p)
        if qp[5]<0: p=np.array(p);p[4]+=np.pi;qp=qp.copy();qp[5:]*=-1
        A=qt[3]/499.0048;r=qv[1]/qt[3];ci=np.clip(qp[6]/qp[5],-1,1);si=np.sqrt(1-ci**2);plx=qp[2];M=(A*(1+r)/si)**3/(p[0]/365.25)**2;a3=A*r/si;aph=qp[5]/plx
        return dict(P=p[0],e=p[1],tp=p[2],w3=np.degrees(p[3])%360,node=np.degrees(p[4])%360,i=np.degrees(np.arccos(ci)),A_s=qt[3],ratio=r,K3=0.,plx=plx,a_phot_mas=qp[5],m3=M/(1+r),mpair=M*r/(1+r),a_AU=A*(1+r)/si,light_pair=(1-aph/a3)*r/(1+r),gamma=qv[0],size_ratio=aph/a3)
def mcmc(m,p0,n=30000,seed=0,st=(60,.02,40,.05,.01)):
    rng=np.random.default_rng(seed);p=np.array(p0,float);c=m.c2(p);cov=np.diag(np.array(st)**2)*.2;ch=[];L=np.linalg.cholesky(cov);acc=0
    for k in range(n):
        q=p+L@rng.normal(size=5)*(1. if rng.random()<.9 else 4.);d=m.c2(q)
        if np.log(rng.random())<(c-d)/2: p,c=q,d;acc+=1
        ch.append(np.r_[p,c])
        if k in(1500,4000,7000,10000): L=np.linalg.cholesky((np.cov(np.array(ch[k//2:])[:,:5].T)+np.diag([1e-2,1e-9,1e-2,1e-9,1e-9]))*2.38**2/5)
    return np.array(ch[12000:]),acc/n
if __name__=='__main__':
    m=M('102929927','1121970222222273280');best=None
    from scipy.optimize import minimize
    for P,e,tp,w in((4170,.13,1323,26),(4741,.17,1612,52),(5389,.23,1684,56)):
        for O in(5,185):
            r=minimize(m.c2,[P,e,tp,np.radians(w),np.radians(O)],method='Nelder-Mead',options=dict(initial_simplex=np.array([[P,e,tp,np.radians(w),np.radians(O)]]+[[P+(k==0)*150,e+(k==1)*.05,tp+(k==2)*80,np.radians(w)+(k==3)*.15,np.radians(O)+(k==4)*.03] for k in range(5)]),maxiter=4000))
            if best is None or r.fun<best.fun: best=r
    rt,rv,rp,*_=m.parts(best.x);print('best chi2',round(best.fun,1),'times %.1f/%d velocities %.1f/%d positions %.1f/%d'%((rt**2).sum(),len(rt),(rv**2).sum(),len(rv),(rp**2).sum(),len(rp)));print({k:round(float(v),3) for k,v in m.derived(best.x).items()})
    for sets in('tv','vp','tp'):
        mm=M('102929927','1121970222222273280',sets=sets);r=minimize(mm.c2,best.x,method='Nelder-Mead',options=dict(maxiter=4000));print('only',sets,round(r.fun,1),'at shared best',round(mm.c2(best.x),1),'P %.0f e %.2f'%tuple(r.x[:2]))
    H=[]
    for s in range(3):
        ch,a=mcmc(m,best.x,26000,s);H.append(ch);print('chain',s,'accept %.2f'%a,'P median %.0f'%np.median(ch[:,0]),flush=True)
    H=np.concatenate(H)[::20];D=[m.derived(h[:5]) for h in H];R={k:np.percentile([d[k] for d in D],[2.5,16,50,84,97.5]).tolist() for k in D[0]}
    for k,v in R.items(): print('%-11s %9.3f  68%% %.3f .. %.3f   95%% %.3f .. %.3f'%(k,v[2],v[1],v[3],v[0],v[4]))
    json.dump(dict(best=best.x.tolist(),R=R),open('tri3_102929927.json','w'));np.save('tri3_102929927.npy',H)
