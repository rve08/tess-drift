import sys;sys.path.insert(0,'/home/claude/rv/tri');import future as F,lc,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
ch=np.load('mc_0.npy');p=ch[np.argmin(ch[14000:,0])+14000,1:];q=lc.lq(p,0.)
e=F.eclipses(p,-1800,8800,1);X=[];Y=[]
for x in e:
    g=x[0]+np.linspace(-.25,.25,41);X.append(F.yr(x[0]));Y.append(100*(1-lc.flux(g,q).min()))
fig,ax=plt.subplots(2,1,figsize=(8,8.4),gridspec_kw=dict(height_ratios=[1.25,1]));a=ax[0];B='#1f77b4'
a.plot(X,Y,color=B,lw=1.6,label='gravity model')
a.axvspan(2009.36,2013.36,color='#999',alpha=.18,lw=0);a.text(2009.5,8.6,'Kepler watched:\nno eclipses',fontsize=9)
d=lc.d;D=[]
for k in range(lc.sid.max()):
    ix=lc.segs[k];y=lc.rows[ix,1];s=lc.meta[k]
    if len(ix)<80 or abs(s[2]-3508.41)<.2: continue
    tt=lc.rows[ix,0];u=abs(tt-s[2]);dep=100*(1-np.median(y[u<.05])/np.median(y[u>.24])) if (u<.05).sum()>5 and (u>.24).sum()>5 else 0
    if dep>7: D.append((F.yr(s[2]),dep))
D=np.array(D);a.plot(D[:,0],D[:,1],'o',color='k',ms=5,label='TESS, single eclipses',zorder=5)
As=[(2014.6,.93*2,.30*2),(2015.4,.99*2,.29*2),(2016.3,2.04*2,.66*2)];As=np.array(As);a.errorbar(As[:,0],As[:,1],As[:,2],fmt='s',color='#d95f02',ms=5,label='ASAS-SN, average during eclipse')
a.set_ylabel('light lost in the deeper eclipse (%)');a.set_xlim(2009,2039);a.legend(frameon=False,fontsize=9,loc='center',bbox_to_anchor=(.57,.3));a.set_title('TIC 26542657: eclipses that switched on in 2013 and should stop in 2037',fontsize=11,loc='left')
b=ax[1];p0=p.copy();lc.setup(p[:14],tmin=-1830,tmax=4500,h=.4)
V=lc.V;o=None
import types
lc.MIR=-1. if True else 1.
for M in(1.,-1.):
    lc.MIR=M;r=lc.res(p,True);c=(np.clip(r['pos'],-5,5)**2).sum()
    if o is None or c<o[0]: o=(c,M,r)
lc.MIR=o[1];lc.setup(p[:14],h=.4)
def cen(t):
    x=lc.positions(t);lB=p[17]*(1-p[24]);c=((1-lB-p[24])*x[:,0:2]+lB*x[:,3:5]+p[24]*x[:,6:8])/lc.AU;ct,st=np.cos(p[23]),np.sin(p[23]);return (ct*c[:,0]-st*c[:,1])*lc.MIR,st*c[:,0]+ct*c[:,1]
ea,no=cen(lc.pt);s,c=np.sin(lc.psi),np.cos(lc.psi);A=np.c_[lc.PB,lc.pf+ea*s+no*c];k=abs(o[2]['pos'])<5;sol=np.linalg.lstsq(A[k],lc.pw[k],rcond=None)[0];res=lc.pw-A@sol;ux=np.array([np.sin(np.radians(161.2)),np.cos(np.radians(161.2))]);proj=s*ux[0]+c*ux[1]
g=np.linspace(lc.pt.min(),lc.pt.max(),900);G=cen(g);along=(G[0]*ux[0]+G[1]*ux[1])*sol[4];mod=(ea*ux[0]+no*ux[1])*sol[4];use=k&(abs(proj)>.55)
b.plot(F.yr(g),along,color=B,lw=1.6,label='gravity model');b.plot(F.yr(lc.pt[use]),mod[use]+res[use]/proj[use],'o',color='k',ms=4,label='Gaia, single visits (straight motion removed)')
b.set_ylabel('wobble on the sky (thousandths\nof an arcsecond)');b.set_xlabel('year');b.legend(frameon=False,fontsize=9,loc='upper right');b.set_ylim(-2.6,3.4)
for a_ in ax: a_.spines[['top','right']].set_visible(False);a_.grid(alpha=.25)
plt.tight_layout();plt.savefig('/mnt/user-data/outputs/chat2/SPOILER_three_body.png',dpi=130);print(D[:3],D[-3:],use.sum(),k.sum(),'pos chi2',o[0])
from datetime import datetime,timedelta
for j in(2461663.65,2461781.4,2457000-487.): print(j,datetime(2000,1,1,12)+timedelta(days=j-2451545))
