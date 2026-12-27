import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import rvs_fit as rf
d=rf.load(); t=d.t_btjd.to_numpy(float); v=d.radial_velocity.to_numpy(float); sig=d.radial_velocity_error.to_numpy(float)
vo=rf.outer_v(t); tref=2700.
X=np.c_[np.ones_like(t),np.cos(2*np.pi*(t-tref)/rf.P_IN),np.sin(2*np.pi*(t-tref)/rf.P_IN),vo]
q,*_=np.linalg.lstsq(X/sig[:,None],v/sig,rcond=None); r=v-X@q
chi2=np.sum((r/sig)**2); dof=len(t)-4; s2=chi2/dof
cov=np.linalg.inv((X/sig[:,None]).T@(X/sig[:,None]))*s2
K=np.hypot(q[1],q[2]); grad=np.array([0,q[1]/K,q[2]/K,0]); print('K1',K,'sigma',np.sqrt(grad@cov@grad),'chi2',chi2,'dof',dof,'s2',s2)
print('outer amp',q[3],'sigma',np.sqrt(cov[3,3]))
print('gamma',q[0], 'sigma',np.sqrt(cov[0,0]))
# own astrometric orbit prediction for outer amplitude
a0=1.592089/2.930993
Kpred=2*np.pi*a0*rf.AU_KM*np.sin(np.radians(75.9414))/(420.542187*rf.DAY*np.sqrt(1-0.154249071**2))
print('own astrom Kpred',Kpred)
