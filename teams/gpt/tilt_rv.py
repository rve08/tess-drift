from tilt_pos import *
from scipy.optimize import minimize_scalar
sid='1855731952724491520'
def load(folder):
    with open(Path('cache/noorbit')/folder/(sid+'.csv')) as f:return list(csv.DictReader(f))
ep,Q,lag=eclipse_clock()
def phase(t):return (t-ep-lag*outer(t)[-1])/Q
def regression(t,v,w,half=0):
    a=2*np.pi*phase(t)
    h=.05
    dz=(outer(t+h)[-1]-outer(t-h)[-1])/(2*h)
    scale=dz*149597870.7/86400
    X=np.c_[np.ones(len(t)),scale,np.sin(a),np.cos(a)]
    u=np.linalg.lstsq(X/w[:,None],v/w,rcond=None)[0];r=v-X@u
    err=np.sqrt(np.diag(np.linalg.inv((X/w[:,None]).T@(X/w[:,None])))*np.sum((r/w)**2)/(len(t)-4))
    print('fit',len(t),'constant outerAU sin cos',np.round(u,3),'scaled err',np.round(err,3),'rms',round(np.std(r),3),'rv range',np.round(np.percentile(v,[0,50,100]),3))
    return np.c_[t,phase(t)%1,v,w,scale,r]
rv=load('tilt_rv')
t,v,e,b=np.array([[float(a[k] or np.nan) for k in ['obs_time_rv','radial_velocity','radial_velocity_error','vbroad']] for a in rv if a['rv_validity_flag']=='true']).T
t=tdb(t)
print('broad',np.nanpercentile(b,[10,50,90]))
r=regression(t,v,np.hypot(e,.5));np.savetxt('tilt_rvfit.csv',r,delimiter=',',header='btjd,phase,rv,err,kms_per_au,res')
regression(t,v,np.ones(len(v)))
j=np.abs((phase(t)+.25)%.5-.25)>.055
regression(t[j],v[j],np.hypot(e[j],.5))
for i in [t<np.median(t),t>=np.median(t)]:regression(t[i],v[i],np.hypot(e[i],.5))
print('Expected K inner undiluted minimum',2*np.pi*.101/6.319*149597870.7/(Q*86400))
if (Path('cache/noorbit/tilt_phot')/(sid+'.csv')).exists():
    a=load('tilt_phot')
    t,m,b,r=np.array([[float(a1[k] or np.nan) for k in ['g_obs_time','g_mag','bp_mag','rp_mag']] for a1 in a if a1['g_obs_time'] and a1['g_mag']]).T
    t=tdb(t);x=(phase(t)+.25)%1-.25
    d=1-10**(-.4*(m-np.nanmedian(m)));color=b-r-np.nanmedian(b-r)
    for j in np.argsort(x):
        if abs(x[j])<.045 or abs(x[j]-.5)<.045 or d[j]>.04:print('Gaia',round(t[j],2),round(x[j],4),round(d[j],4),round(color[j],4))

