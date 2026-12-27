import sys;sys.path.insert(0,'code')
from cut_lc import *
from scipy.ndimage import median_filter
import pickle,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
ra,de=222.82988,-49.72345;O={};fig,ax=plt.subplots(5,1,figsize=(16,14))
for a,s in zip(ax,(11,38,65,102,103)):
    T,F,xy,w=load(f'cut/308731030_{s}.fits',ra,de);y,P,ap,bg=clean(T,F,xy,1.7);k=abs(bg-np.median(bg))<12*1.48*np.median(abs(bg-np.median(bg)));ny,nx=ap.shape;print('  shape',ap.shape,'median light %.0f of peak pixel %.0f'%(np.median(y),np.nanmax(np.nanmedian(P,0))),'kept',k.mean().round(2))
    T,y,P=T[k],y[k],P[k];b=np.floor(T*48).astype(int);u,i=np.unique(b,return_inverse=True);c=np.bincount(i);t=np.bincount(i,T)/c;z=np.array([np.median(y[i==j]) for j in range(len(u))]);z/=np.median(z);O[s]=(T,y/np.median(y),P,xy,w,t,z);a.plot(t,z,'k.-',ms=3,lw=.5);a.set_ylabel(s);lo,hi=np.percentile(z,[.3,99.7]);a.set_ylim(min(lo-.01,.93),max(hi+.005,1.02));a.set_xlim(t[0]-.3,t[-1]+.3)
fig.tight_layout();fig.savefig('out/k3087.png',dpi=52);pickle.dump(O,open('out/k3087.pkl','wb'))
