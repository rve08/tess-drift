# Which of the two stars (0.47 arcsec apart) carries which rhythm? Gaia DR4 brightness per visit
import sys;sys.path.insert(0,'code')
import numpy as np,csv
P1,P2=.4112924,.6455515
def rd(x,b='g'):
    L=[]
    for r in csv.DictReader(open(f'gaia/177118376{x}.csv')):
        try:t=float(r[f'{b}_obs_time']);f=float(r[f'{b}_flux']);e=float(r[f'{b}_flux_error'])
        except ValueError:continue
        if np.isfinite(t+f+e):L.append((t-1802.5 if t<4000 else t,f,e,r['transit_id']))
    return np.array([l[:3] for l in L]).reshape(-1,3),[l[3] for l in L]
def fold(t,y,w,P,n):
    x=2*np.pi*(t-2600)/P;A=np.stack([np.ones_like(t)]+[g(k*x) for k in range(1,n+1) for g in(np.cos,np.sin)],1);return A
def chi(y,w,A):
    q=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];return ((y-A@q)**2*w*w).sum(),q
rng=np.random.default_rng(0)
for b in('g','bp','rp'):
    Q={}
    for x in 'ab':
        d,ids=rd(x,b);t,f,e=d.T if len(d) else (np.array([]),)*3
        if len(t)<12:print(b,x,'only',len(t),'points');continue
        y=f/np.median(f);s=np.maximum(e/np.median(f),.002);k=abs(y-1)<.35;t,y,s=t[k],y[k],s[k];Q[x]=(t,y,s,[i for i,g in zip(ids,k) if g]);R={}
        jit=1.48*np.median(abs(y-np.median(y)));w=1/np.hypot(s,.01)
        base=chi(y,w,np.ones((len(t),1)))[0];out=[]
        for nm,P,n in(('0.4113',P1,2),('0.6456',P2,2)):
            A=fold(t,y,w,P,n);A=A[:,[0,3,4]] if nm else A;c,q=chi(y,w,A);amp=np.hypot(q[1],q[2]);nul=[]
            for _ in range(400):c0,q0=chi(y[rng.permutation(len(y))],w,A);nul.append(np.hypot(q0[1],q0[2]))
            out.append('%s d: half-period wave %.2f%% (shuffled 95%%: %.2f%%), phase %.3f'%(nm,100*amp,100*np.percentile(nul,95),np.angle(q[1]-1j*q[2])/2/np.pi))
        # 0.6456 after 0.4113 is taken out
        A=np.c_[fold(t,y,w,P1,2)[:,[0,3,4]],fold(t,y,w,P2,2)[:,[3,4]]];c,q=chi(y,w,A);print(b,'star',x,len(t),'visits, scatter %.2f%%'%(100*y.std()),'|',' | '.join(out),'| both together: %.2f%% and %.2f%%, left %.2f%%'%(100*np.hypot(q[1],q[2]),100*np.hypot(q[3],q[4]),100*(y-A@q).std()))
    if len(Q)==2:
        ia={i:j for j,i in enumerate(Q['a'][3])};com=[(ia[i],j) for j,i in enumerate(Q['b'][3]) if i in ia];print('   visits with both stars:',len(com))
