import numpy as np,glob,os,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
PA,PB=2.2542755,2.5372559;TA,TB=1604.7435,1601.8241
def raw(s,src,col=None):
    h=fits.open(f'/home/claude/rv/et/lc/329/s{s:04d}_{src}.fits');d=h[1].data;col=col or('SAP_FLUX' if 'SAP_FLUX' in d.names else 'RAW_FLUX');t=np.array(d['TIME'],float);y=np.array(d[col],float);q=np.array(d['QUALITY'])
    if src=='QLP': q=q&~4096
    k=np.isfinite(t)&np.isfinite(y)&(q==0);return t[k],y[k]/np.median(y[k]),h[1].header.get('CROWDSAP')
def bin30(t,y):
    dt=np.median(np.diff(t));m=max(1,int(round(30/1440/dt)))
    if m==1: return t,y
    b=np.floor(t/(30/1440)).astype(int);u,i=np.unique(b,return_inverse=True);n=np.bincount(i);k=n>=.6*m;return (np.bincount(i,t)/n)[k],(np.bincount(i,y)/n)[k]
def flat(t,y,mask,win=.9):
    o=np.full(len(t),np.nan)
    for a in range(len(t)):
        k=np.where((abs(t-t[a])<win)&~mask)[0]
        if len(k)<20 or (t[k]<t[a]).sum()<4 or (t[k]>t[a]).sum()<4: continue
        x=t[k]-t[a];w=np.ones(len(k))
        for _ in range(3): c=np.polyfit(x,y[k],2,w=w);r=y[k]-np.polyval(c,x);s=1.48*np.median(abs(r))+1e-9;w=(abs(r)<3.5*s)*1.
        o[a]=c[2]
    return o
def ph(t,P,T,h=0.): return ((t-T)/P-h+.5)%1-.5
S=[(11,'TESSSPOC'),(12,'TESSSPOC'),(38,'TESSSPOC'),(64,'TESSSPOC'),(65,'TESSSPOC'),(99,'SPOC'),(100,'SPOC'),(101,'SPOC')]
def prep(S=S,col=None,w=.13):
    out={}
    for s,src in S:
        t,y,c=raw(s,src,col);t,y=bin30(t,y);m=np.zeros(len(t),bool)
        for P,T in((PA,TA),(PB,TB)):
            for h in(0,.5): m|=abs(ph(t,P,T,h))*P<w
        o=flat(t,y,m);k=np.isfinite(o)&(abs(y/o-1)<.08);out[s]=(t[k],(y/o)[k]-1,c,m[k])
    return out
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    D=prep();fig,ax=plt.subplots(8,4,figsize=(15,19),sharex='col')
    for i,(s,_) in enumerate(S):
        t,r,c,m=D[s];print(s,'points',len(t),'crowdsap',c,'scatter outside eclipses %.0f ppm'%(1.48e6*np.median(abs(r[~m]))))
        for j,(P,T,h,n) in enumerate(((PA,TA,0,'A main'),(PA,TA,.5,'A second'),(PB,TB,0,'B main'),(PB,TB,.5,'B second'))):
            x=ph(t,P,T,h)*P*24;oth=np.zeros(len(t),bool)
            for hh in(0,.5): oth|=abs(ph(t,PB if j<2 else PA,TB if j<2 else TA,hh))*(PB if j<2 else PA)<.12
            k=abs(x)<8;ax[i,j].plot(x[k&oth],100*r[k&oth],'.',ms=2,color='#ccc');ax[i,j].plot(x[k&~oth],100*r[k&~oth],'.',ms=4,color='k');ax[i,j].set_ylim(-4.6,.8) if j>=2 else ax[i,j].set_ylim(-2.4,.6);ax[i,j].grid(alpha=.3);ax[i,j].set_title(f'S{s} {n}',fontsize=8)
    plt.tight_layout();plt.savefig('r329.png',dpi=65)
