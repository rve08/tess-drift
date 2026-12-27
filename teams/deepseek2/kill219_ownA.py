import pandas as pd,numpy as np
from scipy.optimize import least_squares
d=pd.read_csv('teams/deepseek2/kill219_shifts.csv'); d=d[d.pair=='A'].copy(); P=2.7178520192; c={'p':.046,'s':.536}
d['t']=0.; d['n']=np.nan
for typ in ['p','s']:
 for i,r in d[d.type==typ].iterrows():
  n=int(round(r.tmid/P-c[typ]-r.delta)); d.loc[i,'n']=n; d.loc[i,'t']=(n+c[typ]+r.delta)*P
# shared period with separate p/s offsets
t=d.t.to_numpy();n=d.n.to_numpy(float);typ=(d.type=='s').to_numpy(float); sig=np.maximum(d.err.to_numpy()*P*86400,5)
X=np.c_[np.ones(len(t)),typ,n];q=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)[0];res=(t-X@q)*86400;print('Pfit',q[2]); print(d[['type','sector','t','delta','err']].to_string(index=False)); print('OC p',np.round(res[typ==0],1),'s',np.round(res[typ==1],1)); print('chi2',np.sum((res/sig)**2))
# fit sinusoid in O-C with linear terms and shared s for p/s? just search frequency using model O-C = c0+c1*(t-t0)+A cos +B sin; with separate type offsets/slopes? use shared period? do simple on residual with constant+sinus P scan, allow p/s separate offsets? residual relative linear already; add c0(typ) + sin
# weighted fit residual = c0type + a cos(wt)+b sin(wt)
best=[]
for Pout in np.exp(np.linspace(np.log(100),np.log(1000),8000)):
 w=2*np.pi/Pout; A=np.c_[ (typ==0), (typ==1), np.cos(w*t),np.sin(w*t)]; qq=np.linalg.lstsq(A/sig[:,None],res/sig,rcond=None)[0]; rr=res-A@qq; chi=np.sum((rr/sig)**2); best.append((chi,Pout,np.hypot(qq[2],qq[3]),qq))
best.sort(key=lambda z:z[0]);
for z in best[:5]: print('P',round(z[1],1),'chi',round(z[0],1),'amp_s',round(z[2],1))
# no-sine chi2 and linear refit? residual mean per type absorbed; compute null chi2 with type offsets
A0=np.c_[(typ==0),(typ==1)];q0=np.linalg.lstsq(A0/sig[:,None],res/sig,rcond=None)[0]; print('null chi2',np.sum(((res-A0@q0)/sig)**2),'dof',len(res)-2)
# model without p/s separate slopes (shared period) maybe
