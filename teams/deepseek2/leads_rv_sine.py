import numpy as np,pandas as pd
for tic in ['238878215','76748236']:
 d=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); d=d[d.rv_validity_flag.astype(str).str.lower()=='true']
 t=d.obs_time_rv.to_numpy()-1802.5; y=d.radial_velocity.to_numpy(); se=d.radial_velocity_error.to_numpy(); tm=t.mean()
 Pin=0.35127664949341814 if tic=='238878215' else 0.420466363
 print('\n===',tic,'n',len(t))
 out=[]
 for P in np.exp(np.linspace(np.log(200),np.log(100000),500)):
  th=2*np.pi*(t-tm)/P; phi=2*np.pi*t/Pin
  X=np.c_[np.ones_like(t),np.cos(th),np.sin(th),np.cos(phi),np.sin(phi)]
  q,*_=np.linalg.lstsq(X/se[:,None],y/se,rcond=None); r=y-X@q; out.append((np.sum((r/se)**2),P,r.std(),q))
 out.sort(key=lambda z:z[0])
 for z in out[:8]: print('  P %.0f chi2 %.0f rms %.2f amp_long %.2f amp_in %.2f'%(z[1],z[0],z[2],np.hypot(z[3][1],z[3][2]),np.hypot(z[3][3],z[3][4])))
 # only long, no inner
 out=[]
 for P in np.exp(np.linspace(np.log(200),np.log(100000),500)):
  th=2*np.pi*(t-tm)/P; X=np.c_[np.ones_like(t),np.cos(th),np.sin(th)]
  q,*_=np.linalg.lstsq(X/se[:,None],y/se,rcond=None); r=y-X@q; out.append((np.sum((r/se)**2),P,r.std(),q))
 out.sort(key=lambda z:z[0])
 print(' no-inner best:')
 for z in out[:5]: print('  P %.0f chi2 %.0f rms %.2f amp %.2f'%(z[1],z[0],z[2],np.hypot(z[3][1],z[3][2])))
