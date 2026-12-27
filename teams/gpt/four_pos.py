from four_data import *
from scipy.optimize import minimize
def raw(s=sid):
    out=[]
    for r in csv.DictReader(open('cache/noorbit/tri_ast/'+s+'.csv')):
        def vec(k):return np.array([float(i) if i.strip() not in ('','null') else np.nan for i in r[k].strip('()').split(',')])
        z=vec('centroid_pos_al');e=vec('centroid_pos_error_al')
        j=np.isfinite(z+e)&np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])
        if sum(j)<4 or not r['obs_time_bary_corr'] or not r['parallax_factor_al']:continue
        jd=(np.mean(vec('obs_time_tcb')[j])+float(r['obs_time_bary_corr']))/8.64e13
        th=np.radians(np.mean(vec('scan_pos_angle')[j]))
        out.append([jd,th,float(r['parallax_factor_al']),np.median(z[j]),np.hypot(.05,1.253*max(mad(z[j]),np.median(e[j]))/np.sqrt(sum(j)))])
    t,a,l,y,err=np.array(out).T
    t=Time(t+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
    x=t/1000-1;sn=np.sin(a);cs=np.cos(a)
    A=np.c_[sn,cs,sn*x,cs*x,l]
    return t,A,y,err
def orbit(t,p,e,m):
    a=2*np.pi*(t-1600)/p+m
    E=a+.85*e*np.sign(np.sin(a))
    for j in range(9):E-=(E-e*np.sin(E)-a)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sin(E)*np.sqrt(1-e*e)
def solve(s=sid,p=979,free=True):
    t,A,y,e=raw(s)
    def fit(q,full=False):
        x,z=orbit(t,*q)
        B=np.c_[A,x[:,None]*A[:,:2],z[:,None]*A[:,:2]]
        c=np.linalg.lstsq(B/e[:,None],y/e,rcond=None)[0];r=(B@c-y)/e
        if full:return c,r
        return r
    base=(A@np.linalg.lstsq(A/e[:,None],y/e,rcond=None)[0]-y)/e
    sols=[]
    for m in np.arange(0,6.28,.6):
        f=least_squares(fit,[p,.5,m],bounds=([p*(.7 if free else .999999),0,-20],[p*(1.4 if free else 1.000001),.94,20]),loss='soft_l1',f_scale=2,x_scale='jac')
        sols.append(f)
    f=min(sols,key=lambda a:a.cost)
    c,r=fit(f.x,True)
    print(s,len(t),'base',round(base@base,1),'fit',round(r@r,1),'robust',round(f.cost*2,1),'orbit',np.round(f.x,5),'errors',np.round(np.diag(np.linalg.pinv(f.jac.T@f.jac))**.5,5),'coeff',np.round(c[-4:],5))
    return f.x,c
if __name__=='__main__':
    q,c=solve()
    q,c=solve(free=False)
    np.savetxt('four_pos.csv',np.r_[q,c],delimiter=',')
