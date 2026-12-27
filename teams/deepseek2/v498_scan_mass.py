import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_analysis as va
D=pd.read_csv('teams/deepseek2/v498_oc_eclmean.csv')
def get(pn):
 q=D[D.pair==pn]; return q.time_btjd.to_numpy(),q.oc_seconds.to_numpy(),q.err_seconds.to_numpy()
def chis(P,tp):
 out={}
 for pn in ['A','B']:
  t,y,sig=get(pn); G,M=va.shapes(t,P,va.EOUT,va.OMEGA,tp); tm=t.mean(); X0=np.c_[np.ones_like(t),t-tm]; X=np.c_[X0,G,M]; w=1/sig
  q0,*_=np.linalg.lstsq(X0*w[:,None],y*w,rcond=None); q1,*_=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)
  c0=np.sum(((y-X0@q0)/sig)**2); c1=np.sum(((y-X@q1)/sig)**2); out[pn]=(c0,c1,q1)
 return out
base=chis(va.POUT,va.TPERI); s0=sum(base[pn][0]-base[pn][1] for pn in out) if False else sum(base[pn][0]-base[pn][1] for pn in ['A','B'])
print('base dchi',s0,'A',base['A'][0]-base['A'][1],'B',base['B'][0]-base['B'][1])
Ps=va.POUT+np.linspace(-2*va.POUT_ERR,2*va.POUT_ERR,21); tps=va.TPERI+np.linspace(-2*va.TPERI_ERR,2*va.TPERI_ERR,21)
best=[]
for P in Ps:
 for tp in tps:
  o=chis(P,tp); best.append((sum(o[p][0]-o[p][1] for p in ['A','B']),P,tp,o))
best.sort(key=lambda x:-x[0]); print('best joint:',best[0][0],best[0][1],best[0][2], 'base at Gaia',s0)
print('best qA',np.round(best[0][3]['A'][2],1),'qB',np.round(best[0][3]['B'][2],1))
# full-cycle ranges at Gaia fit
for pn in ['A','B']:
 q=base[pn][2]; t=np.linspace(0,va.POUT,10000); G,M=va.shapes(t); pred=q[2]*G+q[3]*M
 print(pn,'full-cycle delay ptp %.0f s; G-term ptp %.0f; M-term ptp %.0f; s %.1f d %.1f'%(np.ptp(pred),np.ptp(q[2]*G),np.ptp(q[3]*M),q[2],q[3]))
# masses with light fraction f=.12, ratio from lighttime |sB/sA|
sA=base['A'][2][2]; sB=base['B'][2][2]; r=abs(sB/sA)
a_phot=0.37840493639761597/0.5179327017922625; P=291.2610943199075/365.25; f=.12
a_rel=a_phot*(1+f)/((1-f*r)/(1+r)); M=a_rel**3/P**2
print('r=%.2f a_phot=%.3f a_rel=%.2f Mtotal=%.1f MA=%.1f MB=%.1f'%(r,a_phot,a_rel,M,M*r/(1+r),M/(1+r)))
for f in [0.0,0.12,0.2]:
 a_rel=a_phot*(1+f)/((1-f*r)/(1+r)); M=a_rel**3/P**2; print('f',f,'Mtot %.1f'%M)
