# as quad4, but each pair's orbit may be tilted against the outer orbit (circular pairs; Borkovits et al. 2015 form)
import sys;sys.path.insert(0,'code')
from quad4 import *
def ph5(s,mA,mB,sg,P,e,Tp,w,i,iA,nA,iB,nB):
    m=mA+mB;a=(m*(P/365.25)**2)**(1/3);G,M=shapes(s.x,P,e,Tp,w);v,_=kepv(s.x,P,e,Tp);u=v+w;o=np.zeros(len(s.x))
    for p,ot,j,n in(('A',mB,iA,nA),('B',mA,iB,nB)):
        S=np.sin(2*u-2*n)+e*(np.sin(u+w-2*n)+np.sin(3*u-w-2*n)/3);k=np.char.startswith(s.k,p);s2=np.sin(j)**2;o+=k*((sg if p=='A' else -sg)*a*ot/m*np.sin(i)*499.0048*G+3/4/np.pi*s.q.P[p]**2/P*(ot/m)*(1-e*e)**-1.5*DAY*((2/3-s2)*M+.5*s2*S))
    return o
for t in map(int,sys.argv[1:]):
    g=GA[t];s=T_(t);f=lambda k:float(g[k]);P0,dP,e0,de,T0,dT,w0,dw,i0=f('P_out_d'),f('P_out_err'),f('e'),f('e_err'),f('t_peri_btjd_tcb'),f('t_peri_err'),np.radians(f('omega_deg')),np.radians(f('omega_err')),np.radians(f('incl_deg'));Q_=np.linalg.qr(np.stack(s.base,1)/(s.e*s.f)[:,None])[0];pr_=lambda y:y/(s.e*s.f)-Q_@(Q_.T@(y/(s.e*s.f)));yy=pr_(s.y);rng=np.random.default_rng(2);lo=abs(np.pi/2-i0)
    J=5.   # seconds of extra noise are not added; shown as is
    def r(v,sg):return np.r_[yy-pr_(ph5(s,np.exp(v[0]),np.exp(v[1]),sg,P0+v[2]*dP,np.clip(e0+v[3]*de,0,.95),T0+v[4]*dT,w0+v[5]*dw,i0,v[6],v[7],v[8],v[9])),v[2:6],(np.log(np.exp(v[0])+np.exp(v[1]))-np.log(6))/.5]
    R=[]
    for j in range(60):
        x=[np.log(rng.uniform(1.5,5)),np.log(rng.uniform(1.5,5)),0,0,0,0,rng.uniform(lo,1.5),rng.uniform(0,np.pi),rng.uniform(lo,1.5),rng.uniform(0,np.pi)]
        for sg in(1,-1):
            z=least_squares(r,x,args=(sg,),x_scale=[.2,.2,1,1,1,1,.2,.3,.2,.3],max_nfev=60,bounds=([-2,-2,-4,-4,-4,-4,lo,-9,lo,-9],[4,4,4,4,4,4,np.pi/2,12,np.pi/2,12]));R.append((2*z.cost,sg,z.x))
    R.sort(key=lambda q:q[0]);print('==',t,'n',len(s.y),'smallest possible angle %.0f deg'%np.degrees(lo))
    for c,sg,x in R[:6]:print('   misfit %.1f sign %+d A %.2f B %.2f Suns, shifts %s, angles A %.0f B %.0f deg'%(c,sg,np.exp(x[0]),np.exp(x[1]),x[2:6].round(1),*np.degrees(x[[6,8]])))
    c,sg,x=R[0]
    for k in s.kinds:
        i=s.k==k;print('     %s misfit %.0f of %d'%(k,((r(x,sg)[:len(yy)][i])**2).sum(),i.sum()))
