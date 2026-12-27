import sys;sys.path.insert(0,'code')
from cut_lc import *
from scipy.signal import medfilt
PA,TA,sA,PB,TB,sB=np.load('out/t933.npy');ra,de=86.750396,-20.90357;h=lambda t,P,T0:(((t-T0)/P+.5)%1-.5)*P*24
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(4,1,figsize=(15,13));O={}
for a,s in zip(ax,(6,32,33,87)):
    T,F,xy,w=load(f'cut/93373156_{s}.fits',ra,de);y,P,ap,bg=clean(T,F,xy);k=max(1,round(1800/(np.median(np.diff(T))*86400)))
    e=np.r_[0,np.flatnonzero(np.diff(T)>.3)+1,len(T)];tr=np.ones(len(T))
    ec=(abs(h(T,PA,TA))<5)|(abs(h(T,PB,TB))<5)|(abs(h(T,PA,TA+sA*PA))<5)|(abs(h(T,PB,TB+sB*PB))<5)
    from scipy.ndimage import median_filter
    for i,j in zip(e[:-1],e[1:]):
        t=T[i:j];z=y[i:j];g=~ec[i:j]
        if g.sum()<20:tr[i:j]=np.nan;continue
        b=np.arange(t[0],t[-1]+.5,.5);c=[np.median(z[g&(t>=q)&(t<q+.5)]) if (g&(t>=q)&(t<q+.5)).sum()>5 else np.nan for q in b];c=np.array(c);ok=np.isfinite(c);tr[i:j]=np.interp(t,b[ok]+.25,c[ok])
    f=y/tr;O[s]=(T,f,P,xy,tr,w,bg);a.plot(T,f,'.',ms=2,c='.4');a.set_ylim(.85,1.05);a.set_title(str(s))
    for n in range(-700,100):
        for q,c in((TA+n*PA,'b'),(TB+n*PB,'r'),(TA+(n+sA)*PA,'c'),(TB+(n+sB)*PB,'orange')):
            if T[0]<q<T[-1]:a.axvline(q,c=c,lw=.8)
fig.tight_layout();fig.savefig('out/t933c.png',dpi=60);import pickle;pickle.dump(O,open('out/t933c.pkl','wb'))
