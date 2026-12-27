# Outer orbit from eclipse times only (claude1's tables), to fix the predicted speeds before opening any spectrum.
import csv,sys,numpy as np; from scipy.optimize import least_squares
C=299792.458; U='/mnt/user-data/uploads/tess-drift/teams/claude/'
def times(tic):
    R=[r for f in('times.csv','times_extended.csv') for r in csv.DictReader(open(U+f)) if r['tic']==tic]; return np.array([float(r['time_btjd']) for r in R]),np.array([float(r['oc_seconds']) for r in R]),np.array([float(r['err_seconds']) for r in R]),np.array([r['type']=='s' for r in R])
def kep(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi; E=M+e*np.sin(M)
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def fit(tic,Pr,emax=.8,fl=5.,js=None):
    t,y,e,s=times(tic); T=np.median(t); w=1/np.hypot(e,fl); base=np.c_[~s,s,(t-T)/1000]*1.
    def res(q,full=False):
        P,ec,p=q; E=kep(2*np.pi*((t-T)/P-p),ec); D=np.c_[base,np.cos(E)-ec,np.sqrt(1-ec*ec)*np.sin(E)]; D=D[:,D.any(0)]; c,*_=np.linalg.lstsq(D*w[:,None],y*w,rcond=None); r=(y-D@c)*w; return (r,c) if full else r
    B=[]
    for P in np.geomspace(*Pr,25):
        for ec in (.1,.4,.7):
            for p in np.arange(0,1,.125):
                try: z=least_squares(res,[P,ec,p],bounds=([Pr[0],0,-1],[Pr[1],emax,2]),x_scale=[P*.02,.1,.05],max_nfev=40)
                except Exception: continue
                B.append((2*z.cost,*z.x))
    B=np.array(sorted(B)); r,c=res(B[0,1:],True); n=len(t); a,b=c[-2:]; o=dict(tic=tic,n=n,chi2=B[0,0],P=B[0,1],e=B[0,2],Tp=T+(B[0,3]%1)*B[0,1],A=np.hypot(a,b),w=np.degrees(np.arctan2(a,b))%360); o['Kab']=2*np.pi*C*o['A']/(o['P']*86400*np.sqrt(1-o['e']**2)); o['f']=(o['A']/499.0048)**3/(o['P']/365.25)**2
    s2=max(1,B[0,0]/(n-8)); ok=B[B[:,0]<B[0,0]+4*s2]; o['Prange']=(ok[:,1].min(),ok[:,1].max()); o['erange']=(ok[:,2].min(),ok[:,2].max()); K=[]
    for q in ok[:200]: _,c=res(q[1:],True); A=np.hypot(*c[-2:]); K.append(2*np.pi*C*A/(q[1]*86400*np.sqrt(1-q[2]**2)))
    o['Krange']=(min(K),max(K)); return o
if __name__=='__main__':
    import json; J={}
    for tic,Pr in (('141685465',(1500,4500)),('142148228',(900,3000)),('164557531',(700,2000)),('264508409',(300,1000)),('268404844',(2000,5500)),('427240420',(200,500)),('164784457',(80,150))):
        o=fit(tic,Pr); J[tic]={k:(float(v) if np.isscalar(v) and not isinstance(v,str) else v if isinstance(v,str) else [float(x) for x in v]) for k,v in o.items()}; m=2.; g=lambda x:x**3/(m+x)**2-o['f']; from scipy.optimize import brentq; M3=brentq(g,1e-4,200); print(tic,'n %d chi2 %.0f P %.1f (%.0f-%.0f) e %.2f (%.2f-%.2f) A %.0f s w %.0f Tp %.0f | K_pair %.2f (%.1f-%.1f) km/s f(M) %.4f, third star >= %.2f for a 2 Sun pair -> its speed %.1f'%(o['n'],o['chi2'],o['P'],*o['Prange'],o['e'],*o['erange'],o['A'],o['w'],o['Tp'],o['Kab'],*o['Krange'],o['f'],M3,o['Kab']*m/M3),flush=True)
    json.dump(J,open('orbits_times.json','w'))
