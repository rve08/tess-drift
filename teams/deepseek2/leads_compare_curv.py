import numpy as np,pandas as pd
import sys; sys.path.insert(0,'teams/deepseek2')
import leads_oc_models as om
for tic in ['238878215','76748236']:
    d,t,oc,sig=om.get(tic,'QLP'); t_oc=t.mean()
    # O-C quadratic (s) in t days
    def fit_oc(t,oc,deg):
        x=(t-t_oc); X=np.array([x**k for k in range(deg+1)]).T; q,*_=np.linalg.lstsq(X,oc*86400,rcond=None); return q
    q2=fit_oc(t,oc,2); q3=fit_oc(t,oc,3); q4=fit_oc(t,oc,4)
    print('\n===',tic,'t_oc_mean',t_oc,'quadratic coeffs s:',q2,'d2OC/dt2 s/day2',2*q2[2])
    # RV fitted in t days centered at t_oc_mean
    rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
    tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy()
    x=tr-t_oc; 
    for deg in [1,2,3]:
        X=np.array([x**k for k in range(deg+1)]).T
        q,*_=np.linalg.lstsq(X/se[:,None],v/se,rcond=None); r=v-X@q; chi=np.sum((r/se)**2)
        dvdt=q[1] # km/s/day
        print(' RV deg',deg,'dv/dt at t_oc = %.5f km/s/day -> d2OC/dt2 = %.5f s/day2; chi2 %.0f rms %.2f'%(dvdt,dvdt*86400/299792.458,chi,r.std()))
    print(' quadratic O-C d2/dt2 %.5f s/day2; cubic d2 at center %.5f; quartic %.5f'%(2*q2[2],2*q3[2],2*q4[2]))
