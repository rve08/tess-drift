import sys;sys.path.insert(0,'/home/claude/rv/et');from k280b import *
H=np.load('k280_chain.npy');mod=1-np.interp(phase(m.pt),gm,pr,period=1);k=mod<.001
for a in('pt','psi','pf','pw','ps','s','c','B'): setattr(m,a,getattr(m,a)[k])
def orb(h,qp,yr):
    t=(np.asarray(yr)-2014.94)*365.25;P,e,tp,w,O=h[:5];E=E_((T2*(t-tp)/P)%T2,e);X=np.cos(E)-e;Z=np.sqrt(1-e*e)*np.sin(E);u=X*np.cos(w)-Z*np.sin(w);v=X*np.sin(w)+Z*np.cos(w)
    return (u*np.sin(O))*qp[5]+v*np.cos(O)*qp[6],(u*np.cos(O))*qp[5]-v*np.sin(O)*qp[6]
R=[];D=[]
for h in H[::4]:
    qp=m.parts(h[:5])[5];y2=np.linspace(2014.6,2015.7,12);ea,no=orb(h,qp,y2);e1,n1=orb(h,qp,np.linspace(1990.0,1993.2,30));dt=23.8;R.append((qp[3],qp[4],qp[3]+(ea.mean()-e1.mean())/dt,qp[4]+(no.mean()-n1.mean())/dt));D.append(m.derived(h[:5]))
R=np.array(R);md=np.median(R,0);sd=R.std(0);print('motion of the centre of mass (mas/yr): %.2f +- %.2f east, %.2f +- %.2f north'%(md[0],sd[0],md[1],sd[1]))
print('predicted 1991-2015 motion: %.2f +- %.2f, %.2f +- %.2f | TGAS -12.72 +- 0.70, 7.37 +- 0.68 | Tycho-2 (century) -10.4 +- 2.0, 8.3 +- 2.1 | Gaia alone DR4 -11.90, 3.81'%(md[2],sd[2],md[3],sd[3]))
C=np.cov(R[:,2:].T)+np.diag([.703**2,.683**2]);d=np.array([-12.717,7.368])-md[2:];print('mismatch with TGAS: %.1f sigma (2 numbers: chi2 %.1f)'%(np.sqrt(max(0,d@np.linalg.solve(C,d))),d@np.linalg.solve(C,d)))
C=np.cov(R[:,:2].T)+np.diag([4.,4.41]);d=np.array([-10.4,8.3])-md[:2];print('with Tycho-2: chi2 %.1f for 2'%(d@np.linalg.solve(C,d)))
# which orbits agree with TGAS, and what do they say?
chi=((R[:,2]+12.717)/.703)**2+((R[:,3]-7.368)/.683)**2;P=np.array([q['P'] for q in D]);print('best single orbit chi2 with TGAS %.1f at P %.0f; correlation of mismatch with period %.2f'%(chi.min(),P[chi.argmin()],np.corrcoef(chi,P)[0,1]))
# masses against light: third star alone, dust 0.34 +- 0.15 mag
from numpy import interp
MG=[1.6,2.1,2.6,3.05,3.4,3.9,4.35,4.75,5.1,5.6,6.1,6.7,7.2];MM=[1.8,1.6,1.5,1.4,1.3,1.2,1.1,1.0,.93,.86,.78,.70,.65]   # main sequence (Pecaut & Mamajek style)
rng=np.random.default_rng(0);w=[];mms=[]
for q in D:
    lp=np.clip(q['light_pair'],.0,.6);M3=11.232-5*np.log10(1000/q['plx']/10)-rng.normal(.34,.12)-2.5*np.log10(1-lp);ms=interp(M3,MG,MM);  # an evolved star is brighter for its mass: allow 0 to 20% less mass
    lo,hi=ms*.8,ms*1.05;mms.append(ms);w.append(np.exp(-.5*((max(lo-q['m3'],0)+max(q['m3']-hi,0))/.08)**2))
w=np.array(w);print('third star from its light: %.2f Suns if on the main sequence; share of orbits allowed: %.2f'%(np.median(mms),w.mean()))
def wq(x,w,qs):
    i=np.argsort(x);c=np.cumsum(w[i])/w.sum();return np.interp(qs,c,x[i])
wt=w*np.exp(-.5*chi)
for lab,ww in(('orbit only',np.ones(len(w))),('orbit + light',w),('orbit + light + 1991',wt)):
    print(lab,'(effective draws %.0f)'%(ww.sum()**2/(ww**2).sum()),' | '.join('%s %.2f (%.2f..%.2f; 95%% %.2f..%.2f)'%((n,)+tuple(wq(np.array([q[n] for q in D])/(365.25 if n=='P' else 1),ww,[.5,.16,.84,.025,.975]))) for n in('P','e','i','m3','mpair','light_pair','a_AU')))
