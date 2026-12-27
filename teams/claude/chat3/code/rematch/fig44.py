from lfit import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
J=pickle.load(open('j3d.pkl','rb'));z,P,e,T_,a,w_=J['sol'];r=out['441804888'];S=r['S'];x=(S[:,0]-2700)/1000;w=1/np.hypot(S[:,2],7.)
u,v=U(S[:,0],P,e,T_);A=np.c_[np.ones_like(x),x,u,v];c=np.linalg.lstsq(A*w[:,None],S[:,1]*w,rcond=None)[0]
INK,MUT,B,O='#191919','#666666','#257de0','#f47230';plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.edgecolor':'#cccccc','xtick.color':MUT,'ytick.color':MUT,'text.color':INK})
fig,ax=plt.subplots(figsize=(8.6,5),dpi=170);yr=lambda t:2024+(np.asarray(t)-3310.5)/365.25
g=np.linspace(S[0,0]-20,S[-1,0]+30,900);uu,vv=U(g,P,e,T_);xx=(g-2700)/1000;ax.plot(yr(g),np.c_[np.ones_like(g),xx,uu,vv]@c,color=INK,lw=2,label='companion on a stretched orbit (fit)')
for q,cc,n in((0,B,'deeper eclipses'),(1,O,'shallower eclipses')):_,t,y,er=r['m'][q];ax.errorbar(yr(t),y,er,fmt='o',ms=8,mfc=cc,mec='white',mew=1.2,ecolor=cc,elinewidth=1.2,label=n)
ax.axhline(0,color='#cccccc',lw=1,zorder=0);ax.grid(axis='y',color='#e6e6e6');ax.set_axisbelow(True);ax.set_ylabel('eclipses early (−) or late (+), seconds',color=MUT);ax.set_xticks(range(2020,2026))
for k in('top','right'):ax.spines[k].set_visible(False)
fig.suptitle('This pair of stars changed pace in 2024',x=.02,ha='left',fontsize=15,fontweight='bold');fig.text(.02,.9,'TIC 441804888: eclipse times against a perfect clock, one point per TESS sector',color=MUT);ax.legend(frameon=False,fontsize=10,loc='upper left');fig.subplots_adjust(left=.1,right=.97,top=.86,bottom=.09);fig.savefig('fig44.png')
