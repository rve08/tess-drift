import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import rvs_fit as rf
d=rf.load(); t=d['obs_time_rv'].to_numpy(float); v=d['radial_velocity'].to_numpy(float); sig=d['radial_velocity_error'].to_numpy(float)
tref=2700.; X=np.c_[np.ones_like(t),np.cos(2*np.pi*(t-tref)/rf.P_IN),np.sin(2*np.pi*(t-tref)/rf.P_IN)]
q,*_=np.linalg.lstsq(X/sig[:,None],v/sig,rcond=None); r=v-X@q
# circular sinusoid at P_out with fixed frequency
P=rf.P_OUT
XX=np.c_[np.ones_like(t),np.cos(2*np.pi*t/P),np.sin(2*np.pi*t/P)]
qq,*_=np.linalg.lstsq(XX/sig[:,None],r/sig,rcond=None); rr=r-XX@qq
print('outer circular residual fit: amp',np.hypot(qq[1],qq[2]),'chi2',np.sum((rr/sig)**2),'rms',rr.std())
# wait inner was already fitted; outer fit freely.
phase_day=(np.arctan2(qq[2],qq[1])/(2*np.pi))*P % P   # maximum at t where cos(2pi t/P - atan2)=1 -> t=phase_day
print('RV max phase day (mod P, vs t=0):',phase_day)
for label,(e,tp,om) in {'NSSconv':(rf.E_OUT,rf.TP_OUT,rf.OMEGA_OUT),'NSS+P/2':(rf.E_OUT,rf.TP_OUT+P/2,rf.OMEGA_OUT),'refined':(0.154249071,-2363.01311,np.radians(64.02793))}.items():
    ts=np.linspace(0,P,20000); E=rf.E_of_time(ts,P,tp,e); nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); vv=np.cos(nu+om)+e*np.cos(om)
    print(label,'pred max time mod P',ts[np.argmax(vv)],'min',ts[np.argmin(vv)],'pred max-min amp',vv.max()-vv.min())
# print residual vs time sorted
for i in np.argsort(t): print('%.2f %8.2f %8.2f  inner_model %.1f'%(t[i],v[i],r[i],X[i]@q))
