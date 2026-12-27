# From many pulsation modes to one pulse clock per star, then compare with the eclipse clock. Controls: shuffled eclipse delays, and eclipse delays of other stars.
import sys,json,csv,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import clock2 as c2,puls,shared as sh
def load(tic):
    import os
    fn=f'data/clock_{tic}.npz'
    if not os.path.exists(fn):D=c2.track(tic);np.savez(fn,**D);return D
    return {k:v for k,v in np.load(fn).items()}
def common(D,tau0,snmin=8,it=60,floor=.04):
    """one delay per sector shared by all modes; every mode keeps its own phase and a tiny frequency correction. start from tau0 (s) per sector"""
    Z,E,T,F=D['Z'],D['E'],D['T'],D['F'];A=np.abs(Z);sn=A/E[:,None];K=[k for k in range(len(F)) if np.median(sn[:,k])>=snmin];x=T-D['t0'];x=x/np.ptp(x);tau=np.array(tau0,float);n=len(T);info=[]
    ph=np.array([np.angle(Z[:,k])-2*np.pi*((F[k]*(T-D['t0']))%1) for k in K]).T;s=np.array([np.sqrt((E/A[:,k])**2+floor**2) for k in K]).T;f=F[K];good=np.ones(len(K),bool);C=np.zeros(len(K));S=np.zeros(len(K))
    # frequency correction found by search for each mode, given tau
    st=.05/np.ptp(T);df=np.arange(-.015,.015,st);EE=np.exp(-2j*np.pi*np.outer(df,T-D['t0']))
    def modefit(j,tau):
        z=np.exp(1j*(ph[:,j]+2*np.pi*f[j]*tau/86400));w=1/s[:,j]**2;c=(EE*(z*w)[None]).sum(1);i=int(np.argmax(np.abs(c)));return df[i],np.angle(c[i]),np.abs(c[i])/w.sum()
    for r in range(it):
        M=[modefit(j,tau) for j in range(len(K))] if r%10==0 else M
        R=np.array([np.angle(np.exp(1j*(ph[:,j]+2*np.pi*f[j]*tau/86400-2*np.pi*M[j][0]*(T-D['t0'])-M[j][1]))) for j in range(len(K))]).T
        if r%10==0:coh=np.array([m[2] for m in M]);good=coh>.9 if (coh>.9).sum()>=2 else coh>=np.sort(coh)[-2]
        # refine phase + slope of every mode (linear)
        for j in range(len(K)):
            w=1/s[:,j]**2;X=np.c_[np.ones(n),x];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],R[:,j]*np.sqrt(w),rcond=None)[0];M[j]=(M[j][0]+c[1]/(2*np.pi*np.ptp(T)),M[j][1]+c[0],M[j][2]);R[:,j]-=X@c
        W=(2*np.pi*f/86400/s)**2*good[None]*np.exp(-np.clip(np.abs(R)/s/6,0,3));d=-(R*(86400/(2*np.pi*f))[None]*W).sum(1)/np.maximum(W.sum(1),1e-30);tau=tau+.7*d
        X=np.c_[np.ones(n),x];w=W.sum(1);c=np.linalg.lstsq(X*np.sqrt(w)[:,None],tau*np.sqrt(w),rcond=None)[0];tau=tau-X@c        # a constant and a slope cannot be told from a frequency change
    R2=np.array([np.angle(np.exp(1j*(ph[:,j]+2*np.pi*f[j]*tau/86400-2*np.pi*M[j][0]*(T-D['t0'])-M[j][1]))) for j in range(len(K))]).T;dl=-R2*(86400/(2*np.pi*f))[None]
    er=np.array([1.25*1.48*np.median(np.abs(dl[i][good]))/np.sqrt(good.sum()) if good.sum()>=4 else np.nan for i in range(n)]);fe=1/np.sqrt(W.sum(1));er=np.where(np.isfinite(er),np.hypot(er,fe),fe*1.5)
    cost=float(np.sum(np.where(good[None],(R2/s)**2,0)));return tau,er,K,good,np.array([m[2] for m in M]),cost
def slope(tau,er,o,T,eo=0.,extra=0.):
    """tau = k*o + constant + slope*T"""
    s=np.sqrt(er**2+extra**2);X=np.c_[o,np.ones(len(T)),(T-T.mean())/1000]/s[:,None];C=np.linalg.inv(X.T@X);b=C@(X.T@(tau/s));r=tau/s-X@b;return b[0],np.sqrt(C[0,0]),float(r@r)
if __name__=='__main__':
    OUT={}
    for tic in sys.argv[1:]:
        D=load(tic);oc=c2.ecl(tic);g=np.array([q in oc for q in D['S']]);D['Z'],D['E'],D['T'],D['S']=D['Z'][g],D['E'][g],D['T'][g],D['S'][g];o=np.array([oc[q][0] for q in D['S']]);eo=np.array([oc[q][1] for q in D['S']]);T=D['T'];o=o-np.polyval(np.polyfit(T-T.mean(),o,1),T-T.mean())
        best=None
        for k0 in np.arange(-5,5.01,.25):
            r=common(D,k0*o,it=20)
            if best is None or r[5]<best[1][5]:best=(k0,r)
        k0,r=best;tau,er,K,good,coh,cost=common(D,r[0],it=60);ex=0.
        for _ in range(8):
            k,ek,chi=slope(tau,er,o,T,extra=ex);dof=len(T)-3;rr=tau-k*o;rr-=np.polyval(np.polyfit(T,rr,1),T);ex=np.sqrt(max(np.mean(rr**2)*len(T)/dof-np.mean(er**2),0))
        zero=slope(tau,er,o*0+1e-9*np.arange(len(T)),T,extra=ex)[2]
        rng=np.random.default_rng(0);sh_=[]
        for _ in range(5000):p=rng.permutation(len(T));k_,e_,ch=slope(tau,er,o[p],T,extra=ex);sh_.append(ch)
        base=slope(tau,er,np.zeros(len(T))+1e-9*np.arange(len(T))**2,T,extra=ex)[2]
        print('=====',tic,'modes used %d of %d, sectors %d | pulse clock range %.0f s, eclipse clock range %.0f s | k = %.2f +- %.2f, extra scatter %.0f s, median error %.1f s | chi2 with eclipse clock %.0f, without %.0f | shuffled as good: %d of 5000'%(good.sum(),len(K),len(T),np.ptp(tau),np.ptp(o),k,ek,ex,np.median(er),chi,base,(np.array(sh_)<=chi).sum()))
        for q,t,a,b,c,d in zip(D['S'],T,o,eo,tau,er):print('   s%d %.0f eclipses %.0f+-%.0f pulses %.0f+-%.0f'%(q,t,a,b,c,d))
        OUT[tic]=dict(S=D['S'].tolist(),T=T.tolist(),ecl=o.tolist(),e_ecl=eo.tolist(),pul=tau.tolist(),e_pul=er.tolist(),k=k,ek=ek,extra=ex,F=D['F'][K][good].tolist(),coh=coh[good].tolist(),shuffled=int((np.array(sh_)<=chi).sum()))
    old=json.load(open('data/clock3.json')) if __import__('os').path.exists('data/clock3.json') else {};old.update(OUT);json.dump(old,open('data/clock3.json','w'))
