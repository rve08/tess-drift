import sys;sys.path.insert(0,'code')
from quad1 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,__main__;__main__.Q=Q
s=pickle.load(open('out/quad_207137124.pkl','rb'));L=load(207137124);P=(2118.7-1379.15)/23
from quad2 import *
fig,ax=plt.subplots(1,7,figsize=(20,3.6),sharey=True);E=[('S2',1379.15),('S30',2118.70),('S30 second',2134.8),('S96',3919.47),('S96 second',3935.5),('S97',3951.6),('S97 next',3983.75)]
D=dict((l[0],l) for l in L);idx={l[0]:i for i,l in enumerate(s.L)}
for a,(n,c) in zip(ax,E):
    sec=int(n.split()[0][1:]);l=D[sec];T,y=l[2],l[3].copy();i=idx[sec];m=np.zeros(len(T))
    for k,(p,ph,w,q,d,off) in s.K.items():
        n0=np.arange(int((T[0]-s.T['A'])/s.P['A'])-1,int((T[-1]-s.T['A'])/s.P['A'])+2)
        for cc in s.T['A']+(n0+ph)*s.P['A']+off[i]:m+=d[i]*pr(T,cc,w,q,l[4])
    z=y+m;k=abs(T-c)<1.4;a.set_title(n+(' (gap)' if (abs(T-c)<.2).sum()<5 else ''))
    if (abs(T-c)<.2).sum()<5:print(n,c,'no data');continue
    o=(abs(T-c)>.35)&k;z=z/np.median(z[o]);a.plot((T[k]-c)*24,z[k],'.');j=abs(T-c)<.1;print(n,c,'points within 1.4 d',k.sum(),'min %.3f'%z[k].min(),'at %+.1f h'%((T[k]-c)[np.argmin(z[k])]*24),'scatter %.4f'%(1.48*np.median(abs(z[o]-1))))
fig.tight_layout();fig.savefig('out/q207.png',dpi=60)
# coverage: every 0.1 d of S96 and S97 that has data, deepest leftover dip lasting 4 h
for sec in(96,97):
    l=D[sec];T=l[2];i=idx[sec];y=l[3]+s.model(i)[:len(T)] if len(s.L[i][2])==len(T) else l[3];tr=median_filter(y,int(2/l[4])|1);z=y/tr;v=[(np.median(z[abs(T-c)<.1]),c) for c in np.arange(T[0],T[-1],.05) if (abs(T-c)<.1).sum()>15];print(sec,'%.1f-%.1f'%(T[0],T[-1]),'deepest 5-hour dip',min(v),'gaps',[(round(a,1),round(b,1)) for a,b in zip(T[:-1],T[1:]) if b-a>.3])
