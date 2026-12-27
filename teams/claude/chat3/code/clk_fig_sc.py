import os,sys;sys.path.insert(0,'/home/claude/work/sc')
from joint3 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#898781','text.color':'#0b0b0b','xtick.color':'#52514e','ytick.color':'#52514e'})
B_='#2a78d6';O_='#eb6834';yr=lambda t:2019+(np.asarray(t)-1484.5)/365.25
fig,ax=plt.subplots(1,4,figsize=(19,4.6),facecolor='#fcfcfb')
for a,(t,sid,n) in zip(ax,(('255921197','2274766275128228352','BD+70 1123: pulses run opposite, x 1.64'),('202490797','1616781928241415936','HD 136709: pulses run opposite, x 1.14'),('219373406',None,'X Pictoris: pulses run along, x 1.0'),('353854078',None,'SX Draconis: pulses stay on time'))):
    if sid:
        s=G3(t,sid);s.wa=1.;d=pickle.load(open(f'joint3_{t}.pkl','rb'));r1,c1=s.clocks(d['x'][:4],True);x=np.linspace(s.x.min()-60,s.x.max()+60,500);z=s.los(x,d['x']);m=len(s.x);L=lambda c0,c1_,t_:c0+c1_*(t_-s.ref)/1e3
        a.plot(yr(x),c1[4]*z,color='#c3c2b7',lw=2,zorder=0);a.plot(yr(x),c1[5]*z,color='#c3c2b7',lw=2,zorder=0);o,p=s.o-L(c1[0],c1[2],s.x),s.p-L(c1[1],c1[3],s.x);X,eo,ep=s.x,s.eo,s.ep
    else:d=pickle.load(open(f'two_{t}.pkl','rb'));X,o,p,eo,ep=d['x'],d['o'],d['tau'],d['er'],d['sig']
    a.errorbar(yr(X),o,eo,fmt='o',color=B_,ms=7,lw=1.5,label='eclipses');a.errorbar(yr(X),p,ep,fmt='s',color=O_,ms=6,lw=1.5,label='pulses');a.axhline(0,color='#e1e0d9',lw=1,zorder=-1);a.set_title(n,loc='left',fontsize=12);a.grid(axis='y',color='#e1e0d9',lw=.7);a.set_axisbelow(True)
ax[0].set_ylabel('seconds late',color='#52514e');ax[2].legend(frameon=False,loc='upper center');fig.tight_layout();fig.savefig('second_clock_wide.png',dpi=95)
