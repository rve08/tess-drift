import sys;sys.path.insert(0,'/home/claude/rv/sp')
from sn3 import *
class S3(sl.S): pass
def allfit(x,q,half):
    """Gaia + ASAS-SN in one line; Gaia moved by whole half laps onto ASAS-SN"""
    M_=[np.array(v) for v in x['M']];Y=np.array(x['Y']);ok=Y[:,2]<600;Y=Y[ok]
    # single wild pieces out: more than 5 robust sigma from a running middle
    z=Y[:,1]-np.array([np.median(Y[np.argsort(abs(Y[:,0]-a))[:7],1]) for a in Y[:,0]]);s_=1.4826*np.median(abs(z));Y=Y[abs(z)<6*max(s_,60)]
    d=M_[1]-np.interp(M_[0],Y[:,0],Y[:,1]);k0=np.angle(np.mean(np.exp(1j*tau*d/half)))*half/tau;M_[1]-=np.round((d-k0)/half)*half;M_[1]-=np.median(M_[1]-np.interp(M_[0],Y[:,0],Y[:,1]))
    keep=M_[3]==0;G_=[v[keep] for v in M_];sets=[tuple([*G_[:3],np.ones(keep.sum())]),(Y[:,0],Y[:,1],Y[:,2],0*Y[:,0])]
    r=[full(sets,q,x['A'],qd,wv) for qd in(False,True) for wv in(False,True)];return sets,r
def weigh(g_,x,r,sets,F):
    c=F['coef'];off=c[-2];T,y,e,f=[np.concatenate(v) for v in zip(*sets)];y=y-off*f;i=np.argsort(T);sc=max(1,np.sqrt(F['chi2']/(F['n']-F['k'])))
    cl=dict(t=T[i],y=y[i]-np.median(y),e=e[i]*sc,n=np.ones(len(T)),P=M[g_]['P_in'],H=4,depth=0,N=len(T),band='all');n='nh'+g_;sl.S=S3;sl.clock=lambda tic,H=None,chunk=None,pre=None,P0=None:{k:(v.copy() if isinstance(v,np.ndarray) else v) for k,v in cl.items()}
    o,_=sl.whole(n,say=False);return o
def tellw(o):
    z='Z_' if o['blend_need']<20 else 'T_';return 'lap %.0f (%.0f-%.0f) e %.2f'%(*o[z+'P'],o[z+'e'][0])+' m3 %.2f (%.2f-%.2f)'%tuple(o[z+'m3'])+' pair %.2f (%.2f-%.2f)'%tuple(o[z+'mpair'])+' light3 %.2f tilt %.0f size misfit %.1f blend %.1f'%(o[z+'light3'][0],o[z+'tilt'][0],o['tie_cost'],o['blend_need'])
