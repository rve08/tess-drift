from asassn import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
z_=np.load('neo_grid.npz');o=z_['o'];ex=float(z_['extra'])
F=Fit(load());edges=np.array([-.5,-.4,-.3,-.2,-.1,0,.1,.2,.3,.4,.5]);ib=np.digitize(F.oph,edges)-1;u=sorted(set(ib));C=np.array([(ib==i)*1. for i in u]).T
F.setnoise(C);x=F.solve(C,x0=[F.w[ib==i].mean() for i in u]);b=F.boot(C,120,x0=x);e=.5*(np.percentile(b,84,0)-np.percentile(b,16,0));ap=np.array([F.oph[ib==i].mean() for i in u])
np.savez('asassn_phase.npz',p=ap,x=x,e=e);print([(round(float(p_)),0) for p_ in x],np.round(e))
c=J['C'][0];ty=y-DT(t,J['q'],sec)[:,:3]@c[:3];tp=((t-T0)/P0+.5)%1-.5
INK,MUT,GRID='#191919','#666666','#e6e6e6';B,O,A='#257de0','#f47230','#00b894'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,'axes.edgecolor':'#cccccc','xtick.color':MUT,'ytick.color':MUT})
fig,a=plt.subplots(figsize=(8.6,5.6),dpi=170);a.axvspan(-.243,.127,color='#f3f3f1',zorder=0)
g=np.linspace(-.5,.5,800);a.plot(g,[wave(T0+q*P0,J)[0] for q in g],color=INK,lw=2,zorder=3,label='predicted from TESS times + Gaia speeds')
a.plot(g,[wave(T0+q*P0,Mo['plain_sine'])[0] for q in g],color=MUT,lw=1.5,ls=(0,(6,4)),zorder=2,label='plain wave fitted to TESS')
s=sec==0
a.plot(tp[s],ty[s],'o',ms=6.5,mfc=B,mec='white',mew=1,zorder=4,label='TESS (used for the prediction)')
a.errorbar(o[:,1],o[:,2],np.hypot(o[:,3],ex),fmt='o',ms=9,mfc=O,mec='white',mew=1.5,ecolor=O,elinewidth=1.4,zorder=6,label='NEOWISE, one point per visit (new)')
a.errorbar(ap,x,e,fmt='s',ms=8,mfc=A,mec='white',mew=1.5,ecolor=A,elinewidth=1.4,zorder=5,label='ASAS-SN, averaged (new, swing comes out too large)')
a.text(-.058,905,'never seen by TESS',ha='center',color=MUT,fontsize=10.5)
a.axhline(0,color='#cccccc',lw=1,zorder=1);a.set_ylim(-900,980);a.set_xlim(-.5,.5);a.grid(axis='y',color=GRID,lw=1);a.set_axisbelow(True)
a.set_xticks([-.5,-.25,0,.25,.5]);a.set_xticklabels(['−375 days','−187','closest\napproach','+187','+375 days']);a.set_ylabel('eclipses early (−) or late (+), seconds',color=MUT)
for k in('top','right'):a.spines[k].set_visible(False)
fig.suptitle('The 750-day orbit holds where TESS never looked',x=.02,ha='left',fontsize=15,fontweight='bold');fig.text(.02,.905,'TIC 32000625: how early or late its eclipses are, along the outer orbit',color=MUT,fontsize=11)
a.legend(loc='upper center',bbox_to_anchor=(.47,-.13),ncol=2,frameon=False,fontsize=9.5);fig.subplots_adjust(left=.1,right=.94,top=.87,bottom=.27);fig.savefig('steep_part.png')
