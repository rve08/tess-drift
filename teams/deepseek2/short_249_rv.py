import numpy as np,pandas as pd
from scipy.optimize import least_squares
tic='249892331'; d=pd.read_csv(f'teams/deepseek2/cache/leads/short_{tic}_RVS.csv'); print(len(d),d.rv_validity_flag.value_counts().to_dict(),d.outlier_status.value_counts().to_dict())
t=d.obs_time_rv.to_numpy()-1802.5; v=d.radial_velocity.to_numpy(); se=d.radial_velocity_error.to_numpy(); keep=(d.outlier_status.to_numpy()==0)
print('outliers',d[d.outlier_status!=0][['obs_time_rv','radial_velocity','radial_velocity_error','outlier_status']])
print('raw rms',v.std())
Pin=3.0162017
# scan Pout with inner sine + long sine + constant, weighted
for subset in ['all','good']:
 m=np.ones(len(t),bool) if subset=='all' else keep
 tt=t[m]; vv=v[m]; ss=se[m]; out=[]
 for Pout in np.exp(np.linspace(np.log(20),np.log(2000),1000)):
  X=np.c_[np.ones_like(tt),np.cos(2*np.pi*tt/Pin),np.sin(2*np.pi*tt/Pin),np.cos(2*np.pi*tt/Pout),np.sin(2*np.pi*tt/Pout)]
  q,*_=np.linalg.lstsq(X/ss[:,None],vv/ss,rcond=None); r=vv-X@q; out.append((np.sum((r/ss)**2),Pout,np.hypot(q[1],q[2]),np.hypot(q[3],q[4]),r.std()))
 out.sort(key=lambda z:z[0]); print('\n',subset,'best Pout:')
 for z in out[:10]: print('  P %.1f chi2 %.0f Kin %.2f Kout %.2f rms %.2f'%(z[1],z[0],z[2],z[3],z[4]))
 # inner only
 X=np.c_[np.ones_like(tt),np.cos(2*np.pi*tt/Pin),np.sin(2*np.pi*tt/Pin)]; q,*_=np.linalg.lstsq(X/ss[:,None],vv/ss,rcond=None); r=vv-X@q
 print(' inner only chi2 %.0f Kin %.2f rms %.2f'%(np.sum((r/ss)**2),np.hypot(q[1],q[2]),r.std()))
