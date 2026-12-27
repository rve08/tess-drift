"""300 invented-orbit null for the Gaia-shape timing fit (rule criterion 3)."""
from __future__ import annotations
import json,math,pathlib
import numpy as np
import pandas as pd
from scipy.stats import chi2
from quad_fit import orbit_terms,GAIA,TEAM,fit_pair

q=pd.read_csv(TEAM/"quad_measurements"/"sector_times.csv")
refined=json.load(open(TEAM/"cache"/"quad_periods_iter2.json"))
rng=np.random.default_rng(20261225)

def prep(tic,pair):
 d=q[(q.tic==tic)&(q.pair==pair)].sort_values(['kind','sector']).copy()
 kinds=sorted(d.kind.unique()); y=d.time_btjd.to_numpy(float)
 Papprox=float(refined[str(tic)][0 if pair=='A' else 1])
 n=np.zeros(len(y));
 for k in kinds:
  mk=(d.kind==k).to_numpy(); ref=y[mk][np.argmin(d.loc[mk,'sector'])]
  n[mk]=np.rint((y[mk]-ref)/Papprox)
 sig=d.time_err_s.to_numpy(float)/86400
 return d,kinds,y,n,sig

def fit_design(X,y,sig,dcol):
 # weighted least squares; d (last col) constrained >=0
 def solve(cols):
  A=X[:,cols]/sig[:,None]; b=y/sig
  c=np.linalg.lstsq(A,b,rcond=None)[0]; r=y-X[:,cols]@c; return c,float(np.sum((r/sig)**2))
 c,chi=solve(np.arange(X.shape[1]))
 if c[-1]<0:
  c,chi=solve(np.arange(X.shape[1]-1)); c=np.r_[c,0.0]
 return c,chi

for tic in [459959916,95928255]:
 g=GAIA[tic]
 for pair in sorted(q[q.tic==tic].pair.unique()):
  d,kinds,y,n,sig=prep(tic,pair)
  # real fixed-Gaia improvement
  r=fit_pair(q[q.tic==tic],pair,g,allow_orbit=False)
  dchi_real=r['chi2_steady']-r['chi2']; chi2real=r['chi2']
  dfree=len(kinds)+2  # extra s,d
  Ndraw=300; results=[]
  for k in range(Ndraw):
   Pdraw=10**rng.uniform(np.log10(100),np.log10(1500))
   # any phase: tperi such that phase at first epoch uniform
   t0=y.min()
   phase=rng.uniform(0,1)
   tperi=t0-phase*Pdraw
   # arbitrary eccentricity/orientation: stretch of the shape
   edraw=rng.uniform(0,0.85); omdraw=rng.uniform(0,360)
   G,M=orbit_terms(y,Pdraw,edraw,tperi,omdraw)
   X=np.column_stack([(d.kind==k).to_numpy(float) for k in kinds]+[n,G,M])
   c,chi=fit_design(X,y,sig,True)
   results.append(dict(draw=k,P=Pdraw,e=edraw,omega=omdraw,tperi=tperi,chi2=chi,dchi=r['chi2_steady']-chi))
  R=pd.DataFrame(results)
  frac=float(np.mean(R.chi2<=chi2real))  # random as good or better than Gaia
  # Also score by delta-chi2 improvement (same ordinal as chi2)
  print(f"\nTIC {tic} pair {pair}: real chi2={chi2real:.2f} dchi_real={dchi_real:.2f} df={dfree} "
        f"random improvement median={R.dchi.median():.2f} max={R.dchi.max():.2f}; "
        f"fraction random chi2 <= Gaia = {frac:.3f} ({int(round(frac*Ndraw))}/{Ndraw}); "
        f"Gaia better than {100*(1-frac):.1f}%")
  R.to_csv(TEAM/"quad_measurements"/f"null_{tic}_{pair}.csv",index=False)
  # p-value of Gaia improvement vs random distribution (dchi >= real)
  print('  random dchi >= real:',int((R.dchi>=dchi_real).sum()),'/',Ndraw)
