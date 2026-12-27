# Do both data sets fit one orbit? Cost of sharing P, e, Tp, w, and how often simulations of ONE orbit give at least that cost.
import numpy as np, sys
from scipy.optimize import least_squares
from multiprocessing import Pool
from check_model import *
def resid(q,mode,jt,jv,yy,vv,out=False):
    P,h,k,ph=q; e=min(h*h+k*k,.97); w=np.arctan2(k,h); Tp=1950+ph*P; R=[]; c={}
    if mode!='rv':
        st=np.sqrt(e_t**2+np.where(s,jt[1],jt[0])**2); D=design_t(P,e,Tp,w)[0]/st[:,None]; b=np.linalg.lstsq(D,yy/st,rcond=None)[0]; R.append(yy/st-D@b); c['t']=b
    if mode!='time':
        sv=np.sqrt(e_v**2+jv**2); D=design_v(P,e,Tp,w)[0]/sv[:,None]; b=np.linalg.lstsq(D,vv/sv,rcond=None)[0]; R.append(vv/sv-D@b); c['v']=b
    R=np.concatenate(R); return (R,c,e,w,Tp) if out else R
def fit(mode,jt,jv,yy=y,vv=v,starts=None):
    best=None
    for q0 in starts:
        try: r=least_squares(resid,q0,args=(mode,jt,jv,yy,vv),x_scale=[4,.05,.05,.01],bounds=([600,-.96,-.96,-.5],[940,.96,.96,.5]),max_nfev=60)
        except Exception: continue
        if best is None or 2*r.cost<best[0]: best=(2*r.cost,r.x)
    return best
S0=[[750,.70,.09,.006],[754,.61,.08,-.008],[752,.76,.03,-.005],[752,.85,.03,-.012]]
def one(a):
    seed,jt,jv,mt,mv,q=a; rng=np.random.default_rng(seed)
    yy=mt+rng.normal(size=len(t))*np.sqrt(e_t**2+np.where(s,jt[1],jt[0])**2); vv=mv+rng.normal(size=len(tv))*np.sqrt(e_v**2+jv**2)
    st=[list(q)]+S0; return [fit(m,jt,jv,yy,vv,st)[0] for m in('joint','time','rv')]
def test(name,jt,jv,n):
    r={m:fit(m,jt,jv,starts=S0) for m in('joint','time','rv')}
    R,c,e,w,Tp=resid(r['joint'][1],'joint',jt,jv,y,v,True); q=r['joint'][1]
    mt=design_t(q[0],e,Tp,w)[0]@c['t']; mv=design_v(q[0],e,Tp,w)[0]@c['v']
    d=r['joint'][0]-r['time'][0]-r['rv'][0]
    print(name,'scatter',jt,jv,'| chi2 joint %.2f time %.2f rv %.2f | cost of sharing %.2f'%(r['joint'][0],r['time'][0],r['rv'][0],d),'| e: joint %.3f time %.3f rv %.3f'%tuple(r[m][1][1]**2+r[m][1][2]**2 for m in('joint','time','rv')),'P: %.1f %.1f %.1f'%tuple(r[m][1][0] for m in('joint','time','rv')),flush=True)
    if n:
        with Pool(2) as p: X=np.array(p.map(one,[(i,jt,jv,mt,mv,q) for i in range(n)],chunksize=10))
        D=X[:,0]-X[:,1]-X[:,2]; print('   simulations %d, share with cost >= observed: %.3f +- %.3f, median cost %.2f'%(n,np.mean(D>=d),np.sqrt(np.mean(D>=d)*(1-np.mean(D>=d))/n),np.median(D)),flush=True)
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 0
    test('scatter from the joint fit',(15.12,12.25),.95,n)
    test('scatter from the separate fits',(13.87,12.74),.62,n)
    test('5 s floor, 0 for velocities',(5.,5.),0.,0)
    test('quoted errors only',(0.,0.),0.,0)
