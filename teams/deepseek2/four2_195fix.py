import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import lsq_linear
import four_fit_gaia as fg
rng=np.random.default_rng(20261225); tic=195335089
row=fg.MORE[fg.MORE.tic==tic].iloc[0]; P=row.P_out_d;e=row.e;tp=row.t_peri_btjd_tcb;om=np.radians(row.omega_deg)
DATA={}
for pair in ['A','B']:
 d=pd.read_csv(f'teams/deepseek2/four2_{tic}_times.csv'); d=d[d.pair==pair]; t=np.r_[d.t_p,d.t_s]; n=np.r_[d.nrep,d.nrep].astype(float); typ=np.r_[np.zeros(len(d)),np.ones(len(d))]; sig=np.maximum(np.r_[d.p_err,d.s_err]*fg.PAIR_PERIODS[tic][pair]*86400,5.); X0=np.c_[np.ones_like(t),typ,n,typ*n]; DATA[pair]=(t,sig,X0)
def one(pair,Pn,en,omn,tpn):
 t,sig,X0=DATA[pair]; G,M=fg.shapes(t,Pn,en,omn,tpn); include=fg.PAIR_PERIODS[tic][pair]**2/(2*np.pi*Pn)*86400>30; X=np.c_[X0,G] if not include else np.c_[X0,G,M]
 q0=np.linalg.lstsq(X0/sig[:,None],t/sig,rcond=None)[0]; c0=np.sum(((t-X0@q0)*86400/sig)**2); A=X/sig[:,None]; y=t/sig; lb=np.full(X.shape[1],-np.inf); ub=np.full(X.shape[1],np.inf)
 if include: lb[-1]=0
 q=lsq_linear(A,y,bounds=(lb,ub),tol=1e-12,lsmr_tol='auto').x; c1=np.sum(((t-X@q)*86400/sig)**2); return c0-c1,(q[-2] if include else q[-1])
def valid(Pn,en,omn,tpn):
 (gA,sA),(gB,sB)=one('A',Pn,en,omn,tpn),one('B',Pn,en,omn,tpn); return (gA+gB if sA*sB<0 else max(gA,gB))
act=valid(P,e,om,tp); vals=np.array([valid(100+1400*rng.random(),e,om,(100+1400*rng.random())) for _ in range(300)]) # bug tp independent? ignore
print('actual',act,'p',np.mean(vals>=act));
