# Light-travel-time orbit fits with an honest list of alternative outer periods.
import csv,numpy as np,sys
from scipy.optimize import least_squares
def load(tic,types,fn='claude/times.csv'):
    R=[r for r in csv.DictReader(open(fn)) if r['tic']==str(tic) and r['type'] in types]
    return [np.array([float(r[k]) for r in R]) for k in('time_btjd','oc_seconds','err_seconds')]+[np.array([r['type']=='s' for r in R])]
def E(M,e):
    x=M+e*np.sin(M)
    for _ in range(30):x=x-(x-e*np.sin(x)-M)/(1-e*np.cos(x))
    return x
def base(t,P,e,tau):
    EE=E(2*np.pi*((t-tau)/P%1),e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(EE/2),np.sqrt(1-e)*np.cos(EE/2));q=(1-e*e)/(1+e*np.cos(nu))
    return q*np.sin(nu),q*np.cos(nu)
def sol(t,y,w,s,P,e,tau):
    x=(t-t.mean())/1000;c=[(~s)*1.,x]+([s*1.] if s.any() else []);M=np.c_[tuple(c)+base(t,P,e,tau)];b,*_=np.linalg.lstsq(M*w[:,None],y*w,rcond=None)
    return (y-M@b)*w,np.hypot(b[-1],b[-2]),b
def scan(tic,types='ps',floor=5,lo=60,hi=None,fn='claude/times.csv'):
    t,y,e,s=load(tic,types,fn);w=1/np.hypot(e,floor);n=len(t);k0=2+s.any();x=(t-t.mean())/1000
    M=np.c_[tuple([(~s)*1.,x]+([s*1.] if s.any() else []))];b,*_=np.linalg.lstsq(M*w[:,None],y*w,rcond=None);c0=(((y-M@b)*w)**2).sum()
    M2=np.c_[M,x*x];b,*_=np.linalg.lstsq(M2*w[:,None],y*w,rcond=None);cq=(((y-M2@b)*w)**2).sum()
    hi=hi or 2.5*np.ptp(t);f=np.arange(1/hi,1/lo,.12/np.ptp(t));C=np.array([(sol(t,y,w,s,1/q,0.,t[0])[0]**2).sum() for q in f])
    loc=[i for i in range(len(f)) if C[i]==C[max(0,i-2):i+3].min()];loc=sorted(loc,key=lambda i:C[i])[:25];out=[]
    for i in loc:
        best=None
        for e0 in(.05,.4,.7):
            for ph in np.arange(0,1,.2):
                try:r=least_squares(lambda p:sol(t,y,w,s,p[0],p[1],p[2])[0],[1/f[i],e0,t[0]+ph/f[i]],bounds=([lo*.8,0,-1e5],[hi*1.5,.85,1e5]),x_scale=[1/f[i]*.02,.1,1/f[i]*.1],max_nfev=60)
                except Exception:continue
                if best is None or 2*r.cost<best[0]:best=(2*r.cost,*r.x,sol(t,y,w,s,*r.x)[1])
        circ=C[i];out.append(dict(P=best[1],e=best[2],K=best[4],chi=best[0],bic=best[0]+(k0+5)*np.log(n),Pc=1/f[i],chic=circ,bicc=circ+(k0+3)*np.log(n)))
    print(f'\nTIC {tic} n={n} span={np.ptp(t):.0f} d | line chi2={c0:.0f} BIC={c0+k0*np.log(n):.0f} | parabola chi2={cq:.0f} BIC={cq+(k0+1)*np.log(n):.0f}')
    seen=[]
    for o in sorted(out,key=lambda o:min(o['bic'],o['bicc'])):
        if any(abs(o['P']/q-1)<.01 for q in seen):continue
        seen.append(o['P']);a=o['K']*0.00200399;fm=a**3/(o['P']/365.25)**2
        print(f"  P={o['P']:7.1f} d e={o['e']:.2f} K={o['K']:6.1f}s chi2={o['chi']:6.1f} BIC={o['bic']:6.1f} | circular: P={o['Pc']:.1f} chi2={o['chic']:.1f} BIC={o['bicc']:.1f} | f(m)={fm:.4f}")
        if len(seen)==6:break
if __name__=='__main__':
    for t in(427240420,159298033,278296621,155894704,30313682,141622065,261746657):
        try:scan(t,'p' if t in(159298033,) else 'ps')
        except Exception as x:print(t,repr(x))
