# One fit to everything: TESS eclipse times + Gaia's individual spectra. Outer orbit shared; each star's speed from the spectra.
import sys,os; which=sys.argv[1]; NSTEP=int(sys.argv[2]) if len(sys.argv)>2 else 3000
from hyb import *
from t3 import S396
import emcee,time
from multiprocessing import Pool
if which=='396':
    sys.path.insert(0,'/home/claude/work/j3'); cwd=os.getcwd(); os.chdir('/home/claude/work/j3'); import orb; os.chdir(cwd)
    S=S396('396486931'); t,y,e_t,sec2=orb.t,orb.y,orb.e0,orb.ty; TM=2700.; TD,TC=5182,4912; GG=None
else:
    sys.path.insert(0,'/home/claude/work/j1'); import load as L1
    S=Same('32000625'); t,y,e_t,sec2,_,_=L1.timing(); TM=2600.; TD=5182
h=Hyb(S); c=S.c; tv=S.d.t
def timing_ll(P,e,Tp,w,A,jp,js):
    _,Lt=outer(t,P,e,Tp,w); var=e_t**2+np.where(sec2,js,jp)**2; D=np.c_[np.ones_like(t),(t-TM)/1000,sec2*1.]; Y=y-A*Lt; W=1/var; N_=D.T@(D*W[:,None]); b=D.T@(W*Y); co=np.linalg.solve(N_,b); r=Y-D@co
    return -.5*((W*r*r).sum()+np.log(var).sum()+np.linalg.slogdet(N_)[1]),co
def orbit(q): P,h_,k_,ph=q[:4]; e=h_*h_+k_*k_; return P,e,2700+ph*P if which=='396' else 1950+ph*P,np.arctan2(k_,h_)
def lp(q,full=False,spec=True,time_=True):
    P,e,Tp,w=orbit(q); A=q[4]; jp,js=np.exp(q[5:7]); 
    if not(300<P<1100 and e<.9 and A>0 and .5<jp<100 and .5<js<200): return -np.inf
    a,co=timing_ll(P,e,Tp,w,A,jp,js) if time_ else (0,[0,0,0]); 
    if not spec: return a
    out,Lv=outer(tv,P,e,Tp,w); oc=co[0]+co[1]*(tv-TM)/1000+A*Lv; Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e)); ph=((tv-oc/86400-c['T0'])/c['Pin'])%1; sn=np.sin(2*np.pi*ph)
    if which=='396':
        K1,lD,kap,vD,lC,KC,g=q[7:14]
        if lD<0 or lC<0 or KC<0: return -np.inf
        x=h.chi(Kab*out-K1*sn,[(lD,TD,7.,S.vD(kap,vD)),(lC,TC,0,g-KC*out)])
    else:
        KC,lD,kap,vD=q[7:11]
        if lD<0 or KC<0: return -np.inf
        x=h.chi(-KC*out,[(lD,TD,0,S.vD(kap,vD))])
    return a-.5*x
def start():
    if which=='396': return np.array([583.7,np.sqrt(.5)*np.cos(1.592),np.sqrt(.5)*np.sin(1.592),(3218.07-2700)/583.69-1,283.,np.log(4),np.log(12),49.9,.119,150,-15.,.068,28.6,-15.7]),np.array([1,.02,.02,.003,5,.2,.2,.4,.01,6,.5,.007,2,.8])
    return np.array([750.4,.7010,.0898,.0071,435,np.log(15),np.log(12),21.2,.107,156,17.]),np.array([1.5,.02,.03,.005,8,.15,.15,.8,.02,12,1.5])
if __name__=='__main__':
    q0,sg=start(); print('start logp',lp(q0),flush=True); nw=2*len(q0)+4; rng=np.random.default_rng(3); np.random.seed(3); p0=q0+sg*.3*rng.normal(size=(nw,len(q0))); t0=time.time()
    with Pool(1 if len(sys.argv)<4 else int(sys.argv[3])) as pool:
        E=emcee.EnsembleSampler(nw,len(q0),lp,pool=pool,moves=[(emcee.moves.DEMove(),.6),(emcee.moves.DESnookerMove(),.1),(emcee.moves.StretchMove(),.3)]); E.run_mcmc(p0,NSTEP)
    Xs=E.get_chain(discard=NSTEP//3,thin=5,flat=True); np.save(f'full_{which}.npy',Xs); print('steps',NSTEP,'walkers',nw,'autocorr',E.get_autocorr_time(tol=0).max().round(0),'time %.0f s'%(time.time()-t0)); 
    O=[]
    for q in Xs:
        P,e,Tp,w=orbit(q); A=q[4]; Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e)); KC=q[12] if which=='396' else q[7]; fac=1.0361e-7*(1-e*e)**1.5*P; O.append([P,e,np.degrees(w)%360,Tp,A,A*np.sqrt(1-(e*np.cos(w))**2),Kab,KC,fac*(Kab+KC)**2*Kab,fac*(Kab+KC)**2*KC,KC/Kab]+list(q[7:]))
    O=np.array(O); np.save(f'full_{which}_out.npy',O); nm='P e w Tp A semi K_AB K_C Mc_sin3i Mab_sin3i q'.split()+(['K1','lD','kap','vD','lC','KC','vC'] if which=='396' else ['KC','lD','kap','vD'])
    for i,n in enumerate(nm): p=np.percentile(O[:,i],[2.5,16,50,84,97.5]); print('%-10s %9.3f  68%% %9.3f to %9.3f  95%% %9.3f to %9.3f'%(n,p[2],p[1],p[3],p[0],p[4]))
