# three stars, one light centre: offset = (third star - pair) x (f3/F(t) - m3/M).  F = Gaia brightness of the visit, f3 = third star's share outside eclipse
import sys,csv,json;sys.path.insert(0,'/home/claude/rv/et');import numpy as np;from scipy.optimize import least_squares
import posfit;from posfit import TI;from rvonly import E_
T2=2*np.pi;z=np.load('v548_clock.npz');tc=z['tm'];e=z['D'];pd=z['pd'];ee=np.maximum(z['De'],8);pe=np.maximum(z['pe'],10.)
R=[]
for r in csv.DictReader(open('astro/2137780359106512640_EPOCH_PHOTOMETRY.csv')):
    try:R.append((float(r['g_obs_time'])-1802.5,float(r['g_flux'])))
    except ValueError: pass
R=np.array(sorted(R));F0=np.median(np.sort(R[:,1])[-30:]);V=[v for v in posfit.load('astro/2137780359106512640_EPOCH_ASTROMETRY.csv')];X=[]
for v in V:
    j=abs(R[:,0]-v[0]).argmin()
    if abs(R[j,0]-v[0])<.02: X.append((*v[:5],min(R[j,1]/F0,1.01)))
t,psi,pf,w,pe_,F=np.array(X).T;s,c=np.sin(psi),np.cos(psi);yr=(t-1200)/365.25;B=np.c_[s,c,pf,yr*s,yr*c];print('visits with brightness',len(t),'in eclipse (F<0.9)',(F<.9).sum())
sig=np.hypot(pe_,.12)
def geo(tt,P,e_,tp): E=E_((T2*(tt-tp)/P)%T2,e_);return np.cos(E)-e_,np.sqrt(1-e_*e_)*np.sin(E)
def clocks(P,e_,tp,r):
    x,q=geo(tc,P,e_,tp);n=len(tc);X0=np.c_[np.ones(n),(tc-2700)/1000];Z=0*X0;H=np.c_[q,x];X=np.r_[np.c_[X0/ee[:,None],Z,H/ee[:,None]],np.c_[Z,X0/pe[:,None],-r*H/pe[:,None]]];y=np.r_[e/ee,pd/pe];k=np.linalg.lstsq(X,y,rcond=None)[0];return y-X@k,k[4:]
def pos(P,e_,tp,f3,r,full=False,vim=True,keep=None):
    x,q=geo(t,P,e_,tp);g=(f3/F-1/(1+r)) if vim else np.ones(len(t));A=np.c_[B,x*g*c,x*g*s,q*g*c,q*g*s]/sig[:,None];k=slice(None) if keep is None else keep;sol=np.linalg.lstsq(A[k],(w/sig)[k],rcond=None)[0];rr=w/sig-A@sol;return (rr,sol) if full else rr
base=lambda n:(lambda A:((w/sig-A@np.linalg.lstsq(A,w/sig,rcond=None)[0])**2).sum())(np.c_[tuple(B.T)+tuple(yr**k*f for k in range(2,n+1) for f in(s,c))]/sig[:,None])
print('straight line %.0f, +acceleration %.0f, +jerk %.0f'%(base(1),base(2),base(3)))
# a constant vector times (1/F-1): simplest test that the light centre moves with brightness
A=np.c_[B,yr**2*s,yr**2*c,(1/F-1)*s,(1/F-1)*c,(1/F-1)*yr*s,(1/F-1)*yr*c]/sig[:,None];q=np.linalg.lstsq(A,w/sig,rcond=None)[0];print('acceleration + shift with brightness %.0f; shift vector %.2f E %.2f N mas (at 2018.2), change per year %.2f %.2f'%(((w/sig-A@q)**2).sum(),*q[7:9],*q[9:11]))
if __name__=='__main__':
    for P in np.geomspace(1700,3000,14):
        b=None
        for e0 in(.1,.5,.8):
            for k in range(5):
                r=least_squares(lambda q:np.r_[clocks(P,q[0],q[1],q[2])[0],pos(P,q[0],q[1],q[3],q[2])],[e0,2000+k*P/5,1.95,.3],bounds=([0,-1e5,1,.05],[.93,1e5,3.,.7]),x_scale=[.1,P*.05,.1,.05],max_nfev=60,loss='soft_l1',f_scale=3)
                if b is None or r.cost<b.cost:b=r
        cc,ab=clocks(P,*b.x[:3]);rr,sol=pos(P,b.x[0],b.x[1],b.x[3],b.x[2],True);a,i,om,Om=TI(*sol[5:]);wp=np.degrees(np.arctan2(ab[1],ab[0]))%360;As=np.hypot(*ab)
        plx=sol[2];au=a/plx;M=au**3/(P/365.25)**2;sini_clock=As*(1+b.x[2])/499.005/au
        print('P %5.0f (%.2f y) clocks %5.1f positions %6.0f rms %.2f mas | e %.2f tp %.0f ratio %.2f f3 %.2f | w clocks %.0f (mod180 %.0f) positions %.0f | tilt %.0f node %.0f | a %.2f mas = %.2f AU plx %.2f M %.1f Suns | sin i from clocks/size %.2f vs sin(tilt) %.2f'%(P,P/365.25,(cc**2).sum(),(rr**2).sum(),np.std(rr*sig),b.x[0],b.x[1]%P,b.x[2],b.x[3],wp,wp%180,om,i,Om,a,au,plx,M,sini_clock,np.sin(np.radians(i))),flush=True)
