import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np, pandas as pd
import rvs_fit as rf
d=rf.load(); t=d.t_btjd.to_numpy(float); v=d.radial_velocity.to_numpy(float); sig=d.radial_velocity_error.to_numpy(float)
tref=2700.; vo=rf.outer_v(t)
for mask,name in [(np.ones(len(t),bool),'all'),(d.outlier_status.to_numpy()==0,'outlier_status==0'),(d.rv_validity_flag.astype(str).str.lower()=='true','valid')]:
    X=np.c_[np.ones(mask.sum()),np.cos(2*np.pi*(t[mask]-tref)/rf.P_IN),np.sin(2*np.pi*(t[mask]-tref)/rf.P_IN)]
    for outer in (False,True):
        XX=np.c_[X,vo[mask]] if outer else X
        q,*_=np.linalg.lstsq(XX/sig[mask,None],v[mask]/sig[mask],rcond=None); r=v[mask]-XX@q
        print(name,'outer',outer,'n',mask.sum(),'chi2 %.1f Kin %.2f outer %.3f'%(np.sum((r/sig[mask])**2),np.hypot(q[1],q[2]),q[3] if outer else np.nan))
