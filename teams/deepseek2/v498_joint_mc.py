import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_analysis as va
D=pd.read_csv('teams/deepseek2/v498_oc_eclmean.csv')
rng=np.random.default_rng(20261225)
def data(pn):
 q=D[D.pair==pn]; t=q.time_btjd.to_numpy(); y=q.oc_seconds.to_numpy(); sig=q.err_seconds.to_numpy(); tm=t.mean(); return t,y,sig,tm
A=data('A');B=data('B')
def dchi(t,y,sig,tm,P,tp):
 G,M=va.shapes(t,P,va.EOUT,va.OMEGA,tp); X0=np.c_[np.ones_like(t),t-tm]; X=np.c_[X0,G,M]; w=1/sig
 q0,*_=np.linalg.lstsq(X0*w[:,None],y*w,rcond=None); q1,*_=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)
 return np.sum(((y-X0@q0)/sig)**2)-np.sum(((y-X@q1)/sig)**2),q1
dA,qA=dchi(*A,va.POUT,va.TPERI); dB,qB=dchi(*B,va.POUT,va.TPERI)
print('Gaia dchi A %.1f B %.1f sum %.1f'%(dA,dB,dA+dB),'qA',np.round(qA,1),'qB',np.round(qB,1))
vals=[]; opp=0
for _ in range(300):
 P=rng.uniform(100,1500); tp=rng.uniform(0,P); a,_=dchi(*A,P,tp); b,_=dchi(*B,P,tp); vals.append(a+b)
vals=np.array(vals); print('median random sum %.0f; frac>=gaia %.3f rank %d'%(np.median(vals),np.mean(vals>=dA+dB),1+np.sum(vals>=dA+dB)))
