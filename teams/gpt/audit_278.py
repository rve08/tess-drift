# gcc -O3 -shared ../claude/chat3/code/quad_nb.c -o audit_nb.dll
from audit_match import *
import ctypes as ct,json
from scipy.optimize import least_squares
a,b=load()
f=ct.CDLL(str(d.base.resolve()/'audit_nb.dll')).model
ptr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
f.argtypes=[ptr]+[ct.c_double]*4+[ct.c_int,ptr,np.ctypeslib.ndpointer(np.int32)]
f.restype=None
p0=np.array(list(json.load(open('../claude/chat3/tic278352276_model.json')).values()))
r=[v for v in d.read('../claude/chat3/quad_laps_c3_times.csv') if v['tic']=='278352276']
ty=np.array([2*(v['pair']=='B')+(v['eclipse']=='second') for v in r])
sec=np.array([int(v['sector']) for v in r])
t=np.array([float(v['btjd']) for v in r])
err=np.hypot([float(v['err_s']) for v in r],np.where(ty==3,60,25))
x,y=fix(b['278352276',15,'qlp'],15)
dt=np.where(sec==15,np.interp(t,x,y-x),0)
def pred(p,h=.02):
    z=np.empty((4,400));n=np.zeros(4,np.int32)
    f(p,2812.,1683.,3582.,h,400,z,n)
    return np.array([z[i,np.argmin(abs(z[i,:n[i]]-u))] for i,u in zip(ty,t)])
base=(t-pred(p0))*86400
print('n, med, range',len(r),np.median(abs(base)),min(base),max(base),flush=True)
print('S15',base[sec==15],dt[sec==15]*86400,flush=True)
print('bad',[(v['sector'],v['btjd'],round(q)) for v,q in zip(r,base) if abs(q)>600],flush=True)
assert np.median(abs(base))<200
for label,change,use in [('correct',dt,sec>0),('drop',dt,sec!=15),('original',0,sec>0)]:
    def fun(p):return ((t+change-pred(p))*86400/err)[use]
    fit=least_squares(fun,p0,loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=24,diff_step=2e-8)
    q=(t+change-pred(fit.x))*86400
    print(label,fit.nfev,fit.x[12:],np.median(abs(q[use])),np.sqrt(np.mean(q[use]**2)),q[sec==15],flush=True)
    np.savetxt('audit278_'+label+'.csv',np.c_[sec,ty,t+change,err,q],delimiter=',',header='sector,type,btjd,err_s,obs_model_s')
