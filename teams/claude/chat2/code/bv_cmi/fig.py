
import os
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import sys;sys.path.insert(0,'/home/claude/rv/bv');sys.path.insert(0,'/home/claude/rv/et');from td import *
import posfit,matplotlib.pyplot as plt
p=np.load(D+'best.npy').ravel()[-15:];AU=215.032
apply_figure_style(sizes=(11,10,9))
fig,ax=plt.subplots(1,3,figsize=(12.8,4.3),layout='constrained')
d,r_,z,o=res(p,full=True)
def parts(tq):
    q=np.sort(tq);a,b=tri.rvs(q,0),tri.rvs(q,1);out=(p[0]*a+p[1]*b)/(p[0]+p[1]);return q,a-out,out
i=np.argsort(tv);q_,inn,out=parts(tv);slow=v[i]-z[0]-z[1]*inn
P2=203.03;t0=1077.6;f=((tv[i]-t0)/P2)%1
tg=np.linspace(1000,1000+P2,400);_,_,og=parts(tg);fg=((tg-t0)/P2)%1;j=np.argsort(fg)
A=ax[0];sh=np.r_[f,f+1];A.errorbar(sh,np.r_[slow,slow],np.r_[1/w[i],1/w[i]],fmt='o',ms=4,color='#1f5fa8',lw=1,label='Gaia speeds, pair taken out');A.plot(np.r_[fg[j],fg[j]+1],z[2]*np.r_[og[j],og[j]],color='#c2571a',lw=1.6,label='gravity model');A.set(xlabel='Laps of 203 days since closest approach',ylabel='Slow part of the speed (km/s)',title='The bright star swings every 203 days');A.margins(.04);A.set_ylim(None,A.get_ylim()[1]+12);A.legend(loc='upper right')
B=ax[1];Pm=2.682375;kk=np.where(sg>0,np.round((tt-tt[sg>0][0])/Pm),np.round((tt-tt[sg>0][0]-Pm/2)/Pm)+.5)
c=np.polyfit(kk,tt,1);y=(tt-np.polyval(c,kk))*1440;yr=2014.94+tt/365.25;k=np.arange(kk.min()-10,kk.max()+12)
for s,col,l,mk in((1,'#1f5fa8','deeper eclipse','o'),(-1,'#7a3b9a','shallower eclipse','s')):
    g=sg==s;kq=k+(0 if s>0 else .5);off=0 if s>0 else p[3]*.505;tq=p[4]+np.round((np.polyval(c,kq)-p[4]-off)/p[3])*p[3]+off
    ok=(tq>0)&(tq<3725);oo=tri.events([0]*ok.sum(),[1]*ok.sum(),tq[ok],[.45]*ok.sum(),[s]*ok.sum())[:,0];ym=(oo-np.polyval(c,kq[ok]))*1440;B.plot(2014.94+oo/365.25,ym,color='#c2571a',lw=1,label='gravity model' if s>0 else None,zorder=1);B.errorbar(yr[g],y[g],et[g]*1440,fmt=mk,ms=4,color=col,label=l,lw=1,zorder=3)
B.set(xlabel='Year',ylabel='Eclipse early or late (minutes)',title='The two eclipses slide towards each other');B.margins(.04);B.set_ylim(-34,42);B.legend(loc='upper right',ncols=2)
V=posfit.load('/home/claude/rv/et/astro/3095637127870898688_EPOCH_ASTROMETRY.csv');t,psi,pf,wa,pe=np.array([a[:5] for a in V]).T;s_,c_=np.sin(psi),np.cos(psi);yy=(t-1200)/365.25
u=np.argsort(t);x=np.empty((len(t),9));x[u]=tri.positions(t[u]);pr=(p[0]*x[:,0:2]+p[1]*x[:,3:5])/(p[0]+p[1]);rl=(x[:,6:8]-pr)/AU;mir=-1
Xq=np.c_[s_,c_,pf,yy*s_,yy*c_,rl[:,0]*mir*s_+rl[:,1]*c_,rl[:,0]*mir*c_-rl[:,1]*s_];qq=np.linalg.lstsq(Xq,wa,rcond=None)[0];pred=Xq[:,5:]@qq[5:];obs=wa-Xq[:,:5]@qq[:5]
E=ax[2];E.plot([-.5,.5],[-.5,.5],color='#c2571a',lw=1.4,label='perfect agreement');E.plot(pred,obs,'o',ms=4,color='#1f5fa8',label='Gaia positions, one visit each');E.set(xlim=(-.6,.6),ylim=(-.6,.8),xlabel='Shift that the orbit asks for (mas)',ylabel='Shift that Gaia measured (mas)',title='The light centre follows the same orbit');E.legend(loc='upper left')
for a_,l in zip(ax,'abc'): panel_letter(a_,l)
for s in(1,-1): print(s,[(S,round(float(np.median(y[(sg==s)&(tt>a)&(tt<b)])),1)) for S,a,b in((7,1400,1600),(34,2200,2300),(61,2900,3100),(88,3600,3800))])
# Shows: BV CMi: three plots. Slow speed against lap phase, eclipse timing against year for the two kinds of eclipse, measured against expected light-centre shift. One 203-day orbit describes all three.
# Changed: The model line in the middle plot now stops at the last observed eclipses and is shown whole.
# Methods:
# 1. Gaia DR4 speeds per visit, with the 2.68-day motion of the pair taken out by the fitted model.
# 2. Middles of TESS eclipses minus one steady clock fitted to both kinds together; bars are timing errors.
# 3. Model lines: three-body gravity with tides, fitted to the speeds and eclipse times, best solution of two random walks.
# 4. Gaia DR4 positions along the scan, after taking out place, parallax and steady motion; only turn and size of the orbit were fitted here.
os.chdir('/home/claude/results');fig.savefig('bv_cmi.png',dpi=170);check_figure(fig,'bv_cmi.png',final_width_in=13,min_pt=8);plt.close(fig)
