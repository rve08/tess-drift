"""per-sector pulse delays (all modes together) and the fade-in-eclipse test"""
import sys,pickle,numpy as np
from kfit import *
def pulse(d,k0,modes=None):
    """delay per sector; frequency step and constant of each mode fixed by the fit with k0, then freed: common delay per sector from all modes, iterated without the eclipses"""
    g,x,o,er=prep(d);K,sn=good(d);K=[k for k in K if modes is None or k in modes];n=g.sum();tau=k0*o.copy();xm=x-x.mean();S=d['S'][g]
    E=np.maximum(d['E'][g][:,None]/abs(d['Z'][g][:,K]),.05);f=np.array([d['F'][k] for k in K]);ph=np.angle(d['Z'][g][:,K]);w=1/E**2*(sn[g][:,K]>4);nu=f.copy()
    for it in range(60):
        R=np.empty((n,len(K)))
        for j in range(len(K)):
            base=np.exp(1j*(ph[:,j]+2*np.pi*nu[j]*tau/86400));span=np.ptp(xm);G=nu[j]+np.linspace(-.0002 if it else -.012,.0002 if it else .012,41 if it else int(.024*span/.1));m=(w[:,j]*base)[:,None]*np.exp(-2j*np.pi*(xm[:,None]*G%1));c=abs(m.sum(0));nu[j]=G[c.argmax()];c0=np.angle(m[:,c.argmax()].sum())
            r=np.angle(np.exp(1j*(ph[:,j]-2*np.pi*(nu[j]*xm%1)-c0)));R[:,j]=-(r+0)/(2*np.pi*nu[j])*86400
            per=86400/nu[j];R[:,j]=tau+((R[:,j]-tau+per/2)%per-per/2)
        ws=w*(2*np.pi*nu/86400)**2;new=(R*ws).sum(1)/ws.sum(1);
        # remove a line (absorbed by the frequencies)
        c=np.polyfit(xm,new,1,w=np.sqrt(ws.sum(1)));new=new-np.polyval(c,xm)
        if abs(new-tau).max()<.05:tau=new;break
        tau=new
    chi=((R-tau[:,None]-np.polyval(c,xm)[:,None]*0)**2*ws).sum()/max(1,(ws>0).sum()-n-2*len(K));sig=np.sqrt(max(1,chi)/ws.sum(1));return S,x,tau,sig,o,er,chi,nu,f,R,1/np.sqrt(np.maximum(ws,1e-12))
def fade(tic,d,K=None):
    """strength of the pulses in mid-eclipse against outside"""
    R=pickle.load(open(f'res/{tic}.res','rb'));sys.path.insert(0,'/home/claude/work/sc');A=[];p=d['p'];P=d['P'];K,sn=good(d);return R
if __name__=='__main__':
    for a in sys.argv[1:]:
        t,k=a.split(':');d=pickle.load(open(f'res/{t}.pkl','rb'));S,x,tau,sig,o,er,chi,nu,f,R,sr=pulse(d,float(k));print('==',t,'chi2r between modes %.1f'%chi,'frequency steps',np.round(nu-f,5).tolist())
        for r in zip(S,x,o,er,tau,sig):print('   S%d %.0f eclipse %.0f +- %.0f  pulses %.0f +- %.0f'%r)
        pickle.dump(dict(S=S,x=x,tau=tau,sig=sig,o=o,er=er,nu=nu),open(f'two_{t}.pkl','wb'))
