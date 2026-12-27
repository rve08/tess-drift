from slide_fetch import *
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks
tau=2*np.pi
def read(s,k):
    with open(path(s,k)) as f:return list(csv.DictReader(f))
def val(r,key):
    return float(r[key] or np.nan)
def vec(r,n):
    return np.array([float(i) if i.strip() not in ('','null') else np.nan for i in r[n].strip('()').split(',')])
def extract(s):
    ph={r['transit_id']:r for r in read(s,kinds[1]) if r['g_mag'] and r['g_obs_time']}
    a=[]
    for r in read(s,kinds[0]):
        v=ph.get(r['transit_id'])
        if v is None or not r['parallax_factor_al'] or not r['obs_time_bary_corr']:continue
        pos=vec(r,'centroid_pos_al');err=vec(r,'centroid_pos_error_al')
        ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(pos+err)
        if ok.sum()<4:continue
        t=(np.mean(vec(r,'obs_time_tcb')[ok])+float(r['obs_time_bary_corr']))/86400/1e9
        if abs(t-val(v,'g_obs_time'))>.005:continue
        ang=np.radians(np.mean(vec(r,'scan_pos_angle')[ok]))
        z=np.median(pos[ok]);sig=max(np.median(err[ok]),1.4826*np.median(abs(pos[ok]-z)))*1.253/np.sqrt(ok.sum())
        a.append([t,z,sig,ang,val(r,'parallax_factor_al'),val(v,'g_mag'),val(v,'bp_mag')-val(v,'rp_mag'),int(r['blended']=='true' or r['multipeak']=='true'),np.median(vec(r,'colour_factor_al')[ok])])
    b=[]
    for r in read(s,kinds[2]):
        if r['rv_validity_flag']!='true':continue
        v=[val(r,k) for k in ('obs_time_rv','radial_velocity','radial_velocity_error')]
        if np.all(np.isfinite(v)) and v[2]>0:b.append(v)
    return np.array(sorted(a)).T,np.array(sorted(b)).T
def shape(t,p,e,m,w):
    M=tau*(t-2600)/p+m
    E=M.copy()
    for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x=np.cos(E)-e;z=np.sqrt(1-e*e)*np.sin(E)
    U=x*np.cos(w)-z*np.sin(w)
    V=x*np.sin(w)+z*np.cos(w)
    return U,V,np.sqrt(1-e**2)*(-np.sin(E)*np.sin(w)+np.sqrt(1-e*e)*np.cos(E)*np.cos(w))/(1-e*np.cos(E))
def rvsolve(s,b):
    if b.size==0 or b.shape[1]<7:raise ValueError('fewer than 7 RV visits')
    r=ids[s]
    t,y,err=b
    p=float(r['P_in']);P=float(r['lap_guess_d']);e=float(r['stretch_guess'])
    a=tau*(t-2600)/p
    X=np.stack([np.ones(len(t)),np.sin(a),np.cos(a)],axis=1)
    sig=np.hypot(err,1.5)
    Xw=X/sig[:,None]
    H=np.eye(len(t))-Xw@np.linalg.pinv(Xw)
    Y=H@(y/sig)
    freqs=np.linspace(1/14000,1/18,980)
    angle=tau*np.outer(freqs,t-2600)
    A=np.stack([np.sin(angle),np.cos(angle)],axis=2)/sig[None,:,None]
    g=H@A;inv=np.linalg.pinv(g)
    co=inv@Y
    pow=np.sum(((g@co[:,:,None])[:,:,0])**2,axis=1)
    peaks=find_peaks(pow,distance=4)[0]
    starts=[(P,min(.85,e),w) for w in [0,2,4]]
    for k in peaks[np.argsort(-pow[peaks])[:4]]:
        starts.append((1/freqs[k],.15,0))
    sols=[]
    for pg,eg,wg in starts:
        f=1/pg
        ang=tau*f*(t-2600)
        coef=np.linalg.lstsq(H@(np.c_[np.sin(ang),np.cos(ang)]/sig[:,None]),Y,rcond=None)[0]
        m0=np.arctan2(-coef[0],coef[1])-wg
        def residual(q,full=False):
            u,v,g=shape(t,*q)
            B=H@(g/sig)
            K=(B@Y)/(B@B)
            if full:
                c=np.linalg.lstsq(Xw,(y-K*g)/sig,rcond=None)[0]
                return K,c,y-K*g-X@c
            return Y-B*K
        z=least_squares(residual,[pg,eg,m0,wg],bounds=([max(10,pg*.78),0,-14,-13],[max(pg*1.35,20),.9,14,13]),x_scale=[pg*.08,.25,1,1],max_nfev=55,loss='soft_l1',f_scale=3.)
        q=z.x.copy();K,c,rr=residual(q,True)
        if K<0:q[3]+=np.pi;K=-K
        q[2:]%=tau
        sols.append(dict(q=q.tolist(),k=K,chi=2*z.cost,rms=np.std(rr),inner=np.linalg.norm(c[1:]),const=c[0],baseline=Y@Y))
    keep=[]
    for sol in sorted(sols,key=lambda r:r['chi']):
        if keep and sol['chi']-keep[0]['chi']>max(16,keep[0]['chi']*.3):continue
        if all(abs(np.log(sol['q'][0]/v['q'][0]))>.025 for v in keep):keep.append(sol)
        if len(keep)==3:break
    return keep
def ready(s):return all(path(s,k).exists() for k in kinds)
def data(s):
    fn=R/(s+'.npz')
    if not fn.exists():
        a,b=extract(s)
        sol=rvsolve(s,b)
        np.savez(fn,a=a,b=b,sol=json.dumps(sol))
    v=np.load(fn)
    return v['a'],v['b'],json.loads(str(v['sol']))
if __name__=='__main__':
    for s,r in ids.items():
        if ready(s):
            a,b,sol=data(s)
            print(r['tic'],a.shape,b.shape,sol[0],np.percentile(a[5],[5,50,90,100]),flush=True)
