# Finer clocks for TIC 298264838. Pair B: second harmonic in 4.5-day blocks (spots mostly move the first harmonic). Pair A: every eclipse on its own.
import sys,json,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import quad as Q
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.optimize import least_squares
tic='298264838';PA,PB=3.2262020,0.2912768;t,f,s=Q.load(tic);t0=2454.0
def harm(t,P,n):return np.concatenate([[np.cos(2*np.pi*k*(t-t0)/P),np.sin(2*np.pi*k*(t-t0)/P)] for k in range(1,n+1)])
D=Q.split(tic,PA,PB);tA=None
# time of A's main eclipse from the template
ph0=(np.argmin(D['mA'])+.5)/len(D['mA']);T0A=D['t0']+ph0*PA
inA=np.abs((((t-T0A)/PA+.5)%1)-.5)*PA<.13;inA|=np.abs((((t-T0A)/PA+.5-.5)%1)-.5)*PA<.0
sec=np.abs((((t-T0A)/PA-.5+.5)%1)-.5)*PA
B=[];resid=f.copy()
for q in np.unique(s):
    m=np.where(s==q)[0];k=np.floor((t[m]-t[m][0])/4.5).astype(int)
    for j in np.unique(k):
        i=m[k==j]
        if len(i)<1500:continue
        g=~inA[i];H=harm(t[i],PB,8).T;x=t[i]-t[i].mean();X=np.c_[np.ones(len(i)),x,x**2,H];w=g.copy()
        for _ in range(3):c=np.linalg.lstsq(X[w],f[i][w],rcond=None)[0];r=f[i]-X@c;sg=1.48*np.median(np.abs(r[w]));w=g&(np.abs(r)<4*sg)
        cov=np.linalg.inv(X[w].T@X[w])*sg**2;resid[i]=f[i]-X@c;h=c[3:]
        def tau(n):a,b=h[2*n-2],h[2*n-1];A=np.hypot(a,b);return np.arctan2(b,a)/(2*np.pi*n)*PB*86400,sg*np.sqrt(2/w.sum())/A/(2*np.pi*n)*PB*86400,A
        # minima of the fitted wave
        p=np.linspace(0,1,4001)[:-1];W=sum(h[2*n-2]*np.cos(2*np.pi*n*p)+h[2*n-1]*np.sin(2*np.pi*n*p) for n in range(1,9));mi=[x for x in range(4000) if W[x]<W[x-1] and W[x]<W[(x+1)%4000]];mi=sorted(mi,key=lambda x:W[x])[:2]
        B.append((int(q),t[i].mean(),*tau(2),*tau(1),*tau(4),p[mi[0]],p[mi[1]] if len(mi)>1 else np.nan))
B=np.array(B)
def unw(v,P):v=np.array(v)-np.median(v);return (v+P/2)%P-P/2
b2=unw(B[:,2],PB*43200);c=np.polyfit(B[:,1]-2700,b2,1);b2-=np.polyval(c,B[:,1]-2700)
m1=unw(B[:,11],1)*PB*86400;m2=unw(B[:,12],1)*PB*86400
for m in(m1,m2):m-=np.polyval(np.polyfit(B[:,1]-2700,m,1),B[:,1]-2700)
# A: every main eclipse, a flat-bottomed trapezoid with shared shape
n0,n1=int(np.floor((t[0]-T0A)/PA)),int(np.ceil((t[-1]-T0A)/PA));ec=[]
for n in range(n0,n1+1):
    c0=T0A+n*PA;i=np.where(np.abs(t-c0)<.16)[0]
    if len(i)>170 and np.ptp(t[i])>.29:ec.append((n,c0,i))
def trap(x,d,w,g):return -d*np.clip((w-np.abs(x))/g+.0,0,1)
def res(p):
    out=[]
    for k,(n,c0,i) in enumerate(ec):
        x=t[i]-c0-p[3+k];M=trap(x,*p[:3]);r=resid[i]-M;z=t[i]-c0;C=np.polyfit(z,r,1);out.append((r-np.polyval(C,z)))
    return np.concatenate(out)/.0035
p0=np.r_[.092,.08,.03,np.zeros(len(ec))];S=least_squares(res,p0,loss='soft_l1',x_scale=np.r_[.01,.01,.01,np.full(len(ec),.002)]);cov=np.linalg.inv(S.jac.T@S.jac);e=np.sqrt(np.diag(cov))*max(1,np.sqrt(2*S.cost/(len(S.fun)-len(p0))))
oA=S.x[3:]*86400;eA=e[3:]*86400;nA=np.array([x[0] for x in ec]);tAe=np.array([x[1] for x in ec]);wA=1/eA;c=np.polyfit(tAe-2700,oA,1,w=wA);oA-=np.polyval(c,tAe-2700)
print('A shape: depth %.4f half-length %.4f d ingress %.4f d; P_A %.7f; eclipses %d; rms %.0f s, typical error %.0f s'%(*S.x[:3],PA*(1+c[0]/86400),len(ec),np.std(oA),np.median(eA)))
print('B blocks',len(B),'rms second harmonic %.0f s, error %.1f s; amplitude %.4f to %.4f'%(np.std(b2),np.median(B[:,3]),B[:,4].min(),B[:,4].max()));print('primary vs secondary minimum of B: correlation %.2f, rms %.0f and %.0f s'%(np.corrcoef(m1,m2)[0,1],np.std(m1),np.std(m2)))
np.savez('data/quad2_298264838.npz',tB=B[:,1],oB=b2,eB=B[:,3],m1=m1,m2=m2,tA=tAe,oA=oA,eA=eA,sB=B[:,0],PA=PA,PB=PB)
fig,a=plt.subplots(3,1,figsize=(20,16),sharex=True);a[0].errorbar(tAe,oA,eA,fmt='o');a[0].set_title('pair A, each eclipse (s)');a[1].errorbar(B[:,1],b2,B[:,3],fmt='o');a[1].set_title('pair B, second harmonic (s)');a[2].plot(B[:,1],m1,'o',label='deeper minimum');a[2].plot(B[:,1],m2,'s',label='shallower');a[2].legend();fig.tight_layout();fig.savefig('/tmp/q2.png',dpi=45)
