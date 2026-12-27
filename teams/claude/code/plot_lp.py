import sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;sys.path.insert(0,'claude');import ltte as L
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):import rvtest as R
yr=lambda t:2019+(np.asarray(t)-1484.5)/365.25
fig,ax=plt.subplots(1,3,figsize=(17,5.4))
def tim(a,tic,ty,P,e,tau,title):
    t,y,er,s=L.load(tic,ty);w=1/np.hypot(er,5);r,K,b=L.sol(t,y,w,s,P,e,tau);x=(t-t.mean())/1000
    lin=np.where(s,b[2] if s.any() else 0,b[0])+b[1]*x;g=np.linspace(t.min()-60,t.max()+60,1500);q=L.base(g,P,e,tau);a.plot(yr(g),q[0]*b[-2]+q[1]*b[-1],c='#64748b',lw=1.3,label="Gaia's orbit",zorder=1)
    for k,c,l in((~s,'#2563eb','deeper eclipse'),(s,'#ea580c','shallower eclipse')):
        if k.any():a.errorbar(yr(t[k]),(y-lin)[k],er[k],fmt='o',ms=5,c=c,capsize=2,label=l)
    a.set_title(title);a.set_ylabel('Eclipse late (+) / early (−), seconds');a.grid(alpha=.2);a.legend(frameon=False,fontsize=10,loc='upper center',bbox_to_anchor=(.5,-.1),ncol=3)
tim(ax[0],427240420,'ps',322.7055,.2795,794.057,'LP 107-25: eclipses vs 323-day orbit');tim(ax[2],256368884,'p',732.2547,.40465,1094.295,'TIC 256368884: eclipses vs 732-day orbit')
a=ax[1];g=np.linspace(-470,650,1500);q=R.lin(R.v3,R.va,R.e3,R.sv,True)[0];a.plot(yr(g),q[0]+q[1]*R.vel(g,*R.p,R.b),c='#64748b',lw=1.3,label='timing orbit (height and centre fitted)');a.errorbar(yr(R.tr),R.v3,1.6,fmt='o',c='#16a34a',ms=6,capsize=2,label='measured (Irwin et al. 2018)');a.set_title('LP 107-25: speed of the third star');a.set_ylabel('Velocity, km/s');a.grid(alpha=.2);a.legend(frameon=False,fontsize=10,loc='upper center',bbox_to_anchor=(.5,-.1),ncol=3)
a.ticklabel_format(useOffset=False);fig.tight_layout();fig.savefig('/mnt/user-data/outputs/hidden_companions_confirmed.png',dpi=80)
