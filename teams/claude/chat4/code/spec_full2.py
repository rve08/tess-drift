# Final combined fit: TESS eclipse times + Gaia's individual spectra, all stars from clean outside templates.
import sys,os; which=sys.argv[1]; NSTEP=int(sys.argv[2]); MODE=sys.argv[3] if len(sys.argv)>3 else 'both'
sys.argv=['full.py',which]; from full import *; from ext import Ext
E_=Ext(S); TPL=(6587,5182,4912) if which=='396' else (5854,4912)
def lp2(q):
    P,e,Tp,w=orbit(q); A=q[4]; jp,js=np.exp(q[5:7])
    if not(300<P<1100 and e<.9 and A>0 and .5<jp<100 and .5<js<200): return -np.inf
    a,co=timing_ll(P,e,Tp,w,A,jp,js)
    if MODE=='spec': a=-.5*((A-283)/60)**2 if which=='396' else -.5*((A-430)/100)**2     # weak prior only, timing not used
    out,Lv=outer(tv,P,e,Tp,w); oc=co[0]+co[1]*(tv-TM)/1000+A*Lv; Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e)); ph=((tv-oc/86400-c['T0'])/c['Pin'])%1; sn=np.sin(2*np.pi*ph)
    if which=='396':
        K1,vs,vA,kap,vD,KC,vC=q[7:14]
        if KC<0 or not 20<vs<120: return -np.inf
        x,l,_=E_.chi([(TPL[0],vs,vA+Kab*out-K1*sn),(TPL[1],7.,S.vD(kap,vD)),(TPL[2],0,vC-KC*out)],True)
    else:
        KC,vC,kap,vD=q[7:11]
        if KC<0: return -np.inf
        x,l,_=E_.chi([(TPL[0],0,vC-KC*out),(TPL[1],0,S.vD(kap,vD))],True)
    return a-.5*x if (l>0).all() else -np.inf
if __name__=='__main__':
    if which=='396': q0=np.array([581.8,np.sqrt(.519)*np.cos(1.543),np.sqrt(.519)*np.sin(1.543),(2631.26-2700)/581.8,287.,np.log(4),np.log(12),50.2,67.6,-16.4,148,-14.8,28.9,-15.8]); sg=np.array([1,.02,.02,.003,5,.2,.2,.4,1.,.3,6,.5,2,.8])
    else: q0=np.array([750.4,.7010,.0898,.0071,435,np.log(15),np.log(12),19.1,19.2,149,15.7]); sg=np.array([1.5,.02,.03,.005,8,.15,.15,.8,.5,8,1.])
    if which=='320' and MODE=='spec': pass
    print(which,MODE,'start',lp2(q0),flush=True); nw=2*len(q0)+4; rng=np.random.default_rng(3); np.random.seed(3); p0=q0+sg*.3*rng.normal(size=(nw,len(q0)))
    En=emcee.EnsembleSampler(nw,len(q0),lp2,moves=[(emcee.moves.DEMove(),.6),(emcee.moves.DESnookerMove(),.1),(emcee.moves.StretchMove(),.3)]); En.run_mcmc(p0,NSTEP)
    Xs=En.get_chain(discard=NSTEP//3,thin=5,flat=True); np.save(f'f2_{which}_{MODE}.npy',Xs); O=[]
    for q in Xs:
        P,e,Tp,w=orbit(q); A=q[4]; Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e)); KC=q[12] if which=='396' else q[7]; fac=1.0361e-7*(1-e*e)**1.5*P; O.append([P,e,np.degrees(w)%360,Tp,A,A*np.sqrt(1-(e*np.cos(w))**2),Kab,KC,fac*(Kab+KC)**2*Kab,fac*(Kab+KC)**2*KC,KC/Kab,*np.exp(q[5:7])]+list(q[7:]))
    O=np.array(O); np.save(f'f2_{which}_{MODE}_out.npy',O); nm='P e w Tp A semi K_AB K_C Mc_sin3i Mab_sin3i ratio jp js'.split()+(['K1','vsini','v_A','kappa','v_D','K_C','v_C'] if which=='396' else ['K_C','v_C','kappa','v_D']); print('autocorr',En.get_autocorr_time(tol=0).max().round(0))
    for i,n in enumerate(nm): p=np.percentile(O[:,i],[2.5,16,50,84,97.5]); print('%-10s %9.3f  68%% %9.3f to %9.3f  95%% %9.3f to %9.3f'%(n,p[2],p[1],p[3],p[0],p[4]))
