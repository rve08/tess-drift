import sys,json;sys.path.insert(0,'code')
from common import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R={r['tic']:r for r in json.load(open('out/flagged_run.json'))};Tm=TM
B,O,INK,MUT,BG='#257de0','#f47230','#0b0b0b','#52514e','#fcfcfb'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.edgecolor':'#c9c7c0','axes.linewidth':.8,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT})
yr=lambda t:2014+(np.asarray(t,float)+2457000-2456658.5)/365.25
S=[(164557531,'Prediction came true','TESS alone: 1,166 days. With Gaia: 1,170 ± 5'),(38699825,'Prediction came true','TESS alone: 1,468 days. With Gaia: 1,468 ± 2'),(366972961,'Prediction came true','TESS alone: 1,442 days. With Gaia: 1,442 ± 22'),(150361911,'Gaia narrows it down','TESS alone: 2,445 to 4,986 days. With Gaia: 2,449 ± 23'),(268404844,'Gaia points to a shorter wave','TESS alone: 5,600 to 13,900 days. With Gaia: 3,365 ± 180 (open)'),(338071673,'Gaia narrows it down','TESS alone: 63 to 8,600 days. With Gaia: 1,375 ± 22')]
fig,ax=plt.subplots(3,2,figsize=(11,11.6),facecolor=BG)
for a,(t,h,sub) in zip(ax.T.flat,S):
    r=R[t];g=np.array(r['_grid']);a.set_facecolor(BG);W=np.array(r['_curves']['W']);J=np.array(r['_both']);tt=yr(g);d=Tm[Tm.tic==t]
    a.fill_between(tt,W[1]/60,W[3]/60,color='#d9d7d0',lw=0,zorder=1);a.plot(tt,J[1]/60,color=INK,lw=1.3,zorder=2)
    a.scatter(yr(d.time_btjd),d.oc_seconds/60,s=16,color=B,edgecolor=BG,lw=.5,zorder=3)
    y=[(r[f't{k}'],r[f'delay{k}_s'],r[f'err{k}_s']) for k in range(1,7) if r.get(f'good{k}') and r.get(f'n{k}')]
    y2=[(r[f't{k}'],r[f'delay{k}_s'],r[f'err{k}_s']) for k in range(1,7) if r.get(f'n{k}') and not r.get(f'good{k}') and r[f'err{k}_s'] and r[f'err{k}_s']<200]
    for q,mf in((y,O),(y2,BG)):
        if q:q=np.array(q,float);a.errorbar(yr(q[:,0]),q[:,1]/60,q[:,2]/60,fmt='o',ms=8,mfc=mf,mec=O,ecolor=O,elinewidth=2,mew=1.6,zorder=4)
    al=np.r_[d.oc_seconds/60,[v/60 for _,v,_ in y+y2],J[1][(tt>2014.4)&(tt<2026.8)]/60];lo,hi=np.nanmin(al),np.nanmax(al);m=(hi-lo)*.14;a.set_ylim(lo-m,hi+m*1.2);a.set_xlim(2014.2,2027);a.axvline(2018.56,color='#8b8982',lw=1,ls=(0,(4,3)),zorder=0);a.grid(axis='y',color='#e8e6df',lw=.7);a.set_axisbelow(True)
    for s in('top','right'):a.spines[s].set_visible(False)
    a.set_title(f'TIC {t}   {h}',loc='left',fontsize=12,fontweight='bold',pad=22);a.text(0,1.03,sub,transform=a.transAxes,fontsize=10,color=MUT);a.set_xticks(range(2014,2027,2));a.set_ylabel('Eclipses late by (minutes)')
ax[0,0].text(2018.7,ax[0,0].get_ylim()[1]*.97,'TESS starts',fontsize=9,color=MUT,va='top')
from matplotlib.lines import Line2D;from matplotlib.patches import Patch
fig.legend(handles=[Line2D([],[],marker='o',color='none',mfc=B,mec=BG,ms=7,label='TESS eclipses'),Line2D([],[],marker='o',color=O,mfc=O,ms=8,lw=2,label='Gaia, one year each'),Line2D([],[],marker='o',color=O,mfc=BG,mec=O,ms=8,lw=2,label='Gaia, single point (less certain)'),Patch(color='#d9d7d0',label='Wave from TESS alone (68% range)'),Line2D([],[],color=INK,lw=1.3,label='Wave from both')],loc='lower center',ncol=3,frameon=False,fontsize=10.5,bbox_to_anchor=(.5,.005))
fig.suptitle('The waves were already running before TESS started',x=.012,ha='left',fontsize=17,fontweight='bold',y=.988);fig.text(.012,.951,"Eclipse delays from Gaia's brightness measurements of 2014 to 2020 (orange) against TESS (blue)",fontsize=11.5,color=MUT)
fig.subplots_adjust(left=.07,right=.985,top=.885,bottom=.095,hspace=.46,wspace=.17);fig.savefig('out/gaia_light.png',dpi=130,facecolor=BG)
for t,_,_ in S:r=R[t];print(t,r['cls'],r['Pout_tess_lo'],r['Pout_tess'],r['Pout_tess_hi'],'|',r['Pout_both_lo'],r['Pout_both'],r['Pout_both_hi'],'| K',r['K_both_lo'],r['K_both'],r['K_both_hi'],'e',r['e_both_lo'],r['e_both'],r['e_both_hi'])
