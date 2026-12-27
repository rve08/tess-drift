import sys,json;sys.path.insert(0,'code')
from tilt_eval import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R={r['tic']:r for r in json.load(open('out/tilt_all.json')) if 'sec' in r}
INK,INK2,MUT,GRID,BG,BLUE='#0b0b0b','#52514e','#898781','#e1e0d9','#fcfcfb','#257de0'
plt.rcParams.update({'font.size':13,'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':'#c3c2b7','axes.spines.top':False,'axes.spines.right':False})
S=[(260502102,'eclipses grow'),(141685465,'eclipses grow'),(373915220,'eclipses shrink'),(26542657,'eclipses grow')]
yr=lambda t:2000+(np.asarray(t)+2457000-2451544.5)/365.25
f,A=plt.subplots(2,2,figsize=(11,8.6),facecolor=BG)
for a,(t,nm) in zip(A.flat,S):
    r=R[t];c=comb(r['sec']);m=np.median(c[:,3]);c=c[c[:,3]<8*m];s,tm,y,e=c.T;g=yr(tm);first=np.abs(tm-r['season_t'][0])<220;y=y-np.average(y[first],weights=1/e[first]**2);a.set_facecolor(BG);a.grid(axis='y',color=GRID,lw=.8);a.set_axisbelow(True);a.axhline(0,color='#c3c2b7',lw=1)
    a.errorbar(g,y,e,fmt='o',ms=6.5,mfc=BLUE,mec=BG,mew=1,ecolor=BLUE,elinewidth=1,alpha=.95,zorder=2)
    a.set_title(f'TIC {t}: {nm}',loc='left',fontsize=13.5,color=INK,fontweight='bold');a.set_ylabel('Change in tilt (degrees)');a.set_xlim(2018.3,2026.2);a.xaxis.set_major_locator(plt.MultipleLocator(2));last=np.abs(tm-r['season_t'][-1])<260;w1,w2=1/e[first]**2,1/e[last]**2;tot=np.average(y[last],weights=w2);et=np.sqrt(1/w1.sum()+1/w2.sum()+np.var(y[first]-np.average(y[first],weights=w1))/first.sum()+np.var(y[last]-tot)/last.sum());print(t,'first to last season %.3f +- %.3f deg, %.1f years'%(tot,et,(np.average(tm[last])-np.average(tm[first]))/365.25));a.text(.03 if tot>0 else .97,.93,f'{tot:+.2f}° in {(r["season_t"][-1]-r["season_t"][0])/365.25:.1f} years'.replace('-','−'),transform=a.transAxes,ha='left' if tot>0 else 'right',va='top',fontsize=13,color=INK2)
f.suptitle('Four eclipsing pairs are slowly tipping over',x=.012,ha='left',fontsize=18,fontweight='bold');f.text(.012,.928,'Tilt of the pair\'s orbit in every TESS sector, from the shape and duration of both eclipses. Each panel has its own scale.',fontsize=12.5,color=INK2)
f.tight_layout(rect=(0,0,1,.925));f.savefig('out/tilting_pairs.png',dpi=100)
