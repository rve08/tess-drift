from po import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#898781','text.color':'#0b0b0b','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
B='#2a78d6';O='#eb6834';yr=lambda t:2019+(np.asarray(t)-1484.5)/365.25
s,b,x=run('280321964');p=b.x;s.resB(p,'tvp');T=np.linspace(-200,4700,600)
def model(t):
    P,e,E,X,Y=s.orb(np.asarray(t,float),p);d=1-e*np.cos(E);return (X*np.sin(p[3])+Y*np.cos(p[3]))*C_AU_S*s.a,(-np.sin(E)/d*np.sin(p[3])+np.sqrt(1-e*e)*np.cos(E)/d*np.cos(p[3]))*2*np.pi/P*KM*s.a3
def sky(t):
    _,_,_,X,Y=s.orb(np.asarray(t,float),p);u=X*np.cos(p[3])-Y*np.sin(p[3]);v=(X*np.sin(p[3])+Y*np.cos(p[3]))*np.cos(p[5]);o=p[4];return s.b*(u*np.sin(o)+v*np.cos(o)),s.b*(u*np.cos(o)-v*np.sin(o))
fig,ax=plt.subplots(1,3,figsize=(15,4.6),facecolor='#fcfcfb')
q=np.linalg.lstsq(s.At*s.wt[:,None],(s.T[:,1]-model(s.T[:,0])[0])*s.wt,rcond=None)[0];y=s.T[:,1]-s.At@q
for k,c,l in((0,B,'main eclipse'),(1,O,'second eclipse')):m=s.T[:,3]==k;ax[0].errorbar(yr(s.T[m,0]),y[m],s.T[m,2],fmt='o',color=c,ms=6,label=l,lw=1.5)
ax[0].plot(yr(T),model(T)[0],color='#52514e',lw=2,zorder=0);ax[0].set_title('Eclipses arrive late (s)',loc='left');ax[0].legend(frameon=False)
g=np.sum((s.V[:,1]-model(s.V[:,0])[1])*s.wv**2)/np.sum(s.wv**2);ax[1].errorbar(yr(s.V[:,0]),s.V[:,1],1/s.wv,fmt='o',color=B,ms=5,lw=1.2);ax[1].plot(yr(T),model(T)[1]+g,color='#52514e',lw=2,zorder=0);ax[1].set_title('Speed of the bright star (km/s), Gaia',loc='left')
e,n=sky(s.W[:,0]);A=s.Ap[:,:5];co=np.linalg.lstsq(A*s.wp[:,None],(s.W[:,3]-e*s.sn-n*s.cs)*s.wp,rcond=None)[0];r=s.W[:,3]-A@co-e*s.sn-n*s.cs
# half-year means of the residual in both directions
E,N=sky(T);ax[2].plot(E,N,color='#c3c2b7',lw=2);t0=s.W[:,0]
for a in np.arange(t0.min(),t0.max(),120):
    k=(t0>=a)&(t0<a+120)
    if k.sum()<4:continue
    M=np.c_[s.sn[k],s.cs[k]];d=np.linalg.lstsq(M,r[k],rcond=None)[0];ee,nn=sky([t0[k].mean()]);ax[2].plot(ee+d[0],nn+d[1],'o',color=B,ms=7);ax[2].plot([ee[0],ee[0]+d[0]],[nn[0],nn[0]+d[1]],color=B,lw=1)
ax[2].plot(0,0,'+',color='#0b0b0b',ms=11);ax[2].set_aspect('equal');ax[2].invert_xaxis();ax[2].set_title('Path on the sky (thousandths of an arcsec)',loc='left');ax[2].set_xlabel('east (left)');ax[2].set_ylabel('north')
for a in ax[:2]:a.grid(axis='y',color='#e1e0d9',lw=.8);a.set_axisbelow(True)
fig.suptitle('TIC 280321964: one orbit of 11.8 years (grey line) for three kinds of data; likely 11 to 13 years',x=.01,ha='left',fontsize=13);fig.tight_layout();fig.savefig('tic280321964.png',dpi=110)
fig,ax=plt.subplots(figsize=(8,4.6),facecolor='#fcfcfb')
S=[(1776.2,.03824,.00011),(1803.5,.03804,.00029),(1969,.03797,.00049),(2868.7,.03487,.00022),(2895.4,.03486,.00030),(3409.6,.03370,.00024),(3443.1,.03340,.00028)];S=np.array(S);S[:,1:]*=.0372/.0381
ax.errorbar(yr(S[:,0]),100*S[:,1],100*S[:,2],fmt='o',color=B,ms=8,lw=2,label='TESS, one sector each');ax.errorbar([yr(323),yr(1585)],[4.53,3.86],[.18,.25],xerr=[[1,.25],[1,.25]],fmt='s',color=O,ms=8,lw=2,label='Gaia, 4 and 2 eclipse points');ax.set_ylim(0,5);ax.grid(axis='y',color='#e1e0d9',lw=.8);ax.set_axisbelow(True);ax.set_ylabel('light lost in mid-eclipse (%)');ax.legend(frameon=False,loc='lower left');ax.set_title('TIC 377278259: the eclipses are getting shallower',loc='left');fig.tight_layout();fig.savefig('tic377278259.png',dpi=110)
