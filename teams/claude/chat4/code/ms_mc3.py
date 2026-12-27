# eclipse times + spectra (+ Gaia's published orbit as a prior where it exists) fitted together: masses of all three stars
import sys; from joint3 import *; from ctl3 import BEST; import emcee,orb3d,tfit
tic=sys.argv[1]; NS=int(sys.argv[2]); T,q0=BEST[tic]; G_=orb3d.G.get('T'+tic); S=Gen(tic,orbit='gaia' if G_ else 'timing'); E=Fit(S); q0=np.array(q0,float); S.white(q0[2]-q0[0]*S.sn+S.Kab*S.out); E.set()
t,y,er,s=tfit.times(tic); Tm=np.median(t); Wt=1/np.hypot(er,6. if tic=='427240420' else 8.); base=np.c_[~s,s,(t-Tm)/1000]*1.; base=base[:,base.any(0)]; T0,Pi=CK[tic]['p']
def model(q):
    P,ec,Tp,w,A,K1,vsA,g,KC,vC,vsC,K2,vsB=q; Lt=A*outer(t,P,ec,Tp,w)[1]; c,*_=np.linalg.lstsq(base*Wt[:,None],(y-Lt)*Wt,rcond=None); r=(y-Lt-base@c)*Wt; o,L=outer(S.d.t,P,ec,Tp,w); c1=c[-1]; ph=((S.d.t-(c[0]+c1*(S.d.t-Tm)/1000+A*L)/86400-T0)/Pi); sn=np.sin(2*np.pi*ph); Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-ec*ec))
    x=E.chi([(T[0],vsA,g-K1*sn+Kab*o),(T[2],vsC,vC-KC*o),(T[1],vsB,g+K2*sn+Kab*o)]); return (r**2).sum(),x,Kab
def lnp(q):
    P,ec,Tp,w,A,K1,vsA,g,KC,vC,vsC,K2,vsB=q
    if not(0<=ec<.9 and 100<P<9000 and 0<A<5000 and 0<=vsA<120 and 0<=vsC<90 and 0<=vsB<90 and 0<KC<90 and 0<K1<200 and 0<K2<250): return -np.inf
    a,x,_=model(q); l=-.5*(a+x)
    if G_:
        d=[(P-G_[0])/G_[1],(ec-G_[2])/G_[3],(Tp-orb3d.E0-G_[4])/G_[5],((np.degrees(w)-WG+180)%360-180)/G_[7]]; l-=.5*np.dot(d,d)
    else: l-=np.log(P)
    return l
o=S.o; WG=o['w'] if G_ else 0
x0=np.array([o['P'],o['e'],o['Tp'],np.radians(o['w']),o['A'],*q0]); st=np.array([.002*o['P'],.02,.003*o['P'],.03,3,.5,.5,.4,1,1,1,2,2]); rng=np.random.default_rng(0); nw=36; p=x0+st*rng.normal(size=(nw,13)); p[:,[1,6,10,12]]=np.abs(p[:,[1,6,10,12]]); 
print('start',model(x0),'n times',len(t),flush=True)
sm=emcee.EnsembleSampler(nw,13,lnp,moves=[(emcee.moves.DEMove(),.7),(emcee.moves.DESnookerMove(),.1),(emcee.moves.StretchMove(),.2)]); sm.run_mcmc(p,NS); c=sm.get_chain(discard=NS//2,flat=True,thin=5); l=sm.get_log_prob(discard=NS//2,flat=True,thin=5); print('acceptance %.2f'%sm.acceptance_fraction.mean(),'tau',np.round(sm.get_autocorr_time(quiet=True)[:5]))
np.save(f'mc3_{tic}.npy',c); b=c[np.argmax(l)]; print('best',np.round(b,3),model(b)); N_='P e Tp w A K1 vsA g KC vC vsC K2 vsB'.split()
for i,n in enumerate(N_): a=c[:,i] if n!='w' else np.degrees(c[:,i]); print('  %-4s %.4g (%.4g to %.4g)'%(n,*np.percentile(a,[50,16,84])))
P,ec,A,K1,KC,K2=c[:,[0,1,4,5,8,11]].T; Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-ec**2)); Mab=1.0361e-7*(K1+K2)**3*Pi; MA,MB=Mab*K2/(K1+K2),Mab*K1/(K1+K2); MC=Kab*Mab/KC; Mt=1.0361e-7*(Kab+KC)**3*P*(1-ec**2)**1.5
for n,a in (('K_AB',Kab),('M_A sin3i',MA),('M_B sin3i',MB),('M_C = K_AB M_AB/K_C',MC),('total from outer orbit x sin3(i_out)',Mt),('total from masses',Mab+MC)): print('  %-34s %.3f (%.3f to %.3f)'%(n,*np.percentile(a,[50,16,84])))
