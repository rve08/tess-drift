import sys;sys.path.insert(0,'code')
from k3087b import *
t0=np.concatenate([W[1][0],W[2][0]]);rng=np.random.default_rng(9)
def deepest(t,z,P0):
    b=0
    for P_ in P0*np.linspace(.99,1.01,21):
        x=((t-t[0])/P_)%1
        i=np.minimum((x*250).astype(int),249);s=np.bincount(i,1-z,250);n=np.bincount(i,minlength=250);w=max(3,int(round(3.2/24/P_*250)));k=np.ones(w);S=np.convolve(np.r_[s,s[:w]],k,'valid')[:250];N=np.convolve(np.r_[n,n[:w]],k,'valid')[:250];b=max(b,np.max(np.where(N>=6,S/np.maximum(N,1),0)))
    return b
def get(add):
    o=[flat(s,add) for s in(102,103)];t=np.concatenate([q[0] for q in o]);z=np.concatenate([q[1] for q in o]);g=np.isfinite(z)&~((t>4170.5)&(t<4172.3));return t[g],z[g]
real=deepest(*get(None),PA);f=0
for j in range(100):
    c=rng.uniform(4127,4127+PA);d=get(lambda T:sum(.0025*pr(T,c+k*PA,.075,1.6,1/48) for k in range(-1,8)));f+=deepest(*d,PA)>1.15*real
print('real deepest fold 2026: %.3f%%; planted A at one fifth (0.25%%) found above 1.15 times that: %d of 100'%(100*real,f))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':10.5,'axes.titlelocation':'left'});fig,ax=plt.subplots(4,1,figsize=(12,9),sharey=True)
for a,s,n in zip(ax,(11,38,65,102),('April to May 2019','April to May 2021','May 2023','March to May 2026')):
    t,z=flat(s);
    if s==102:t,z=np.r_[t,flat(103)[0]],np.r_[z,flat(103)[1]]
    # flatten again with the dips left out, so that the running median is not pulled down
    a.plot(t,100*z,'.',ms=3,c='#6b6b6b');a.set_title(n);a.set_ylabel('light (%)')
    for T0,P,c,l in((1605.834,11.16709,'#e8590c','pair B'),(1622.545,11.16708,'#e8590c',None),(1601.711,8.21862,'#257de0','pair A'),(2345.498,8.21862,'#257de0',None)):
        q=T0+P*np.arange(-100,400);q=q[(q>t[0])&(q<t[-1])];a.plot(q,np.full(len(q),102.0),'v',c=c,ms=7,label=l)
ax[0].set_ylim(89,103);ax[0].legend(frameon=False,ncol=2,loc='lower right');ax[-1].set_xlabel('days (BJD - 2,457,000); marks: where the early clocks expect an eclipse');fig.tight_layout();fig.savefig('out/kill_308731030.png',dpi=105)
