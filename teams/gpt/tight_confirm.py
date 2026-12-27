from tight_fit import *
from des_times import X
def check(i):
 r=stars[i];f=num(r,'inner_freq');t,y,a,k,_=lc.load(i)
 o=np.array([orbit(r)]+[orbit(x) for x in rows if x['source_id']!=r['source_id']])
 times=[]
 for j in np.unique(k):
    g=k==j;u=t[g];v=a[g];m=np.floor((u-u.min())*f/3)
    for c in np.unique(m):
        h=m==c
        if sum(h)<32 or np.ptp(u[h])*f<2.6:continue
        B=X(u[h],f,6)
        if np.linalg.cond(B)>6:continue
        b=np.linalg.lstsq(B,v[h],rcond=None)[0]
        times.append([u[h].mean(),j,*[np.arctan2(b[l],b[l+6]) for l in [2,4]]])
 t,k,h2,h4=np.array(times).T
 for l,ang in [(2,h2),(4,h4)]:
    dt=np.zeros(len(t));err=dt.copy()
    for j in np.unique(k):
        x=k==j;dt[x]=np.angle(np.exp(1j*ang[x])/np.exp(1j*ang[x]).mean())*86400/(2*np.pi*l*f)
        err[x]=max(10,mad(dt[x]))
    keep=abs(dt)<err*4
    u,g,d,w=[v[keep] for v in [t,k,dt,err]]
    result=trial(u,g,d,w,o)
    print(i,l,len(u),{key:round(float(result[key]),4) for key in ['sigma','swap_p','amp_s','leave_min']})
 # circular shift whole sectors, preserving intra-sector correlation
 t,k,y,e,d=np.loadtxt(D/f'time{i}.txt',ndmin=2).T
 W=1/np.hypot(e,10)
 B=np.c_[k[:,None]==np.unique(k),t-t.mean()]
 Q=np.linalg.qr(B*W[:,None])[0]
 def proj(z):return z-Q@(Q.T@z)
 p,e,tp,w,K=o[0];M=2*np.pi*(t-tp)/p;E=M.copy()
 for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 v=np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
 F=np.c_[template(t,o[:1])[0],(v-M+np.pi)%(2*np.pi)-np.pi+e*np.sin(v),np.sin(2*(v+w)),np.cos(2*(v+w))]
 H=np.linalg.qr(proj(F*W[:,None]))[0]
 rng=np.random.default_rng(71001)
 z=np.zeros((len(t),2001))
 for j in np.unique(k):
    x=k==j;n=sum(x);z[x]=y[x][(np.arange(n)[:,None]+np.r_[0,rng.integers(n,size=2000)])%n]
 z=proj(z*W[:,None]);stat=np.sum((H.T@z)**2,axis=0)/np.sum(z*z,axis=0)
 print(i,'shift',np.mean(stat>=stat[0]))
for i in sys.argv[1:]:check(int(i))
