# TIC 298264838: Gaia's single velocities. Fit pair A's circle, then look for a second, slower swing.
import csv,numpy as np
R=[r for r in csv.DictReader(open('/mnt/user-data/outputs/tess-drift/teams/claude/rvs_all.csv')) if r['tic']=='298264838'];K=list(R[0].keys());print(len(R),K)
tk=[k for k in K if 'time' in k or 'bjd' in k or 'btjd' in k][0];vk=[k for k in K if k in('rv','rv_kms','radial_velocity')][0];ek=[k for k in K if 'err' in k][0]
t=np.array([float(r[tk]) for r in R]);v=np.array([float(r[vk]) for r in R]);e=np.array([float(r[ek]) for r in R]);t=t-2457000 if t[0]>2e6 else t
o=np.argsort(t);t,v,e=t[o],v[o],e[o];print('BTJD %.0f to %.0f, median error %.1f km/s'%(t[0],t[-1],np.median(e)))
P=3.2262001
def base(t,ecc=True):
    M=2*np.pi*(t-2454)/P;L=[np.ones(len(t)),np.cos(M),np.sin(M)]
    if ecc:L+=[np.cos(2*M),np.sin(2*M)]
    return np.array(L).T
def chi(X,j):
    s=np.sqrt(e**2+j**2);c=np.linalg.lstsq(X/s[:,None],v/s,rcond=None)[0];return np.sum(((v-X@c)/s)**2),c
X=base(t,False);c2,c=chi(X,0);print('pair A only: chi2 %.0f for %d, rms of leftovers %.1f km/s, swing %.1f km/s'%(c2,len(t)-3,np.std(v-X@c),np.hypot(*c[1:])))
r=v-X@c;print(' '.join('%.0f:%.0f(%.0f)'%(a,b,d) for a,b,d in zip(t,r,e)))
j=np.sqrt(max(np.var(r)-np.mean(e**2),0));F=[]
for Po in np.exp(np.arange(np.log(20),np.log(3000),.004)):
    w=2*np.pi*t/Po;c3,cc=chi(np.c_[X,np.cos(w),np.sin(w)],0);F.append((c3,Po,np.hypot(*cc[-2:])))
F.sort();sh=[]
for f in F:
    if all(abs(np.log(f[1]/x))>.03 for x in sh):sh.append(f[1]);print('  slow swing P %.1f d: chi2 %.0f, size %.1f km/s'%(f[1],f[0],f[2]))
    if len(sh)==6:break
rng=np.random.default_rng(0);G=[];Pg=np.exp(np.arange(np.log(20),np.log(3000),.01));W=[np.c_[X,np.cos(2*np.pi*t/p),np.sin(2*np.pi*t/p)]/e[:,None] for p in Pg];Q=[np.linalg.qr(w)[0] for w in W]
def best(y):y=y/e;return min(y@y-np.sum((q.T@y)**2) for q in Q)
b0=best(v);z=r
for k in range(500):G.append(best(X@c+rng.permutation(z/e)*e))
print('best chi2 with slow swing %.0f; shuffled leftovers: median %.0f, as good %d of 500'%(b0,np.median(G),np.sum(np.array(G)<=b0)))
np.savez('data/quad_rv.npz',t=t,v=v,e=e)
