import sys,pickle,io,contextlib;sys.path.insert(0,'code')
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','xtick.color':'#555','ytick.color':'#555','axes.titlesize':10.5,'axes.titlelocation':'left'})
B,O,ink='#257de0','#e8590c','#222';fig,ax=plt.subplots(2,2,figsize=(12,8))
for a,t,n in((ax[0,0],255921197,'BD+70 1123'),(ax[0,1],202490797,'HD 136709')):
    q=pickle.load(open(f'out/sc3_{t}.pkl','rb'));a.plot(q['KS'],q['sm'],'-',lw=2,c=B);a.axhline(min(q['G']),c='#999',lw=1,ls='--');a.text(5.9,min(q['G'])*1.04 if t==255921197 else min(q['G'])+12,'best of 300 shuffled',ha='right',va='bottom',color='#555',fontsize=9)
    for k,s in((0,'steady star'),(1,'star in the pair')):a.axvline(k,c='#ddd',lw=1,zorder=0);a.text(k+.08,a.get_ylim()[1]*.995,s,rotation=90,va='top',fontsize=8.5,color='#777')
    a.plot([q['k']],[q['sm'].min()],'o',ms=9,c=O,mec='w');a.text(q['k']-.3,q['sm'].min(),'%.2f'%q['k'],ha='right',va='center',color=ink);a.set_ylim(0,None);a.set_title(f'{n}: which clock makes all pulsations steady?',color=ink);a.set_xlabel('pulse delay / eclipse delay');a.set_ylabel('misfit of the pulsations')
def g(t):
    sys.argv=['x',str(t)];n={}
    with contextlib.redirect_stdout(io.StringIO()):exec(open('code/sc9.py').read(),n)
    return n
n=g(255921197);a=ax[1,0];x=np.linspace(0,1,300);z=n['best'];
for s in(1,-1):a.plot(x,s*126*np.sin(2*np.pi*x),'-',lw=2,c=B if s>0 else O)
a.errorbar(n['ph'],n['vb']-z[0]-n['Vp'],yerr=n['eb'],fmt='o',ms=7,c='#444',mec='w');a.text(.21,133,'star 1',color=ink);a.text(.7,133,'star 2',color=ink);a.set_ylim(-160,160);a.set_title('BD+70 1123: Gaia sees two equal stars in the pair',color=ink);a.set_xlabel('turns of 1.7785 d');a.set_ylabel('speed of the narrow lines (km/s)')
n=g(202490797);a=ax[1,1];p=n['ph1']%1;o=np.argsort(p);z=n['z'];a.plot(x,-z[2]*np.sin(2*np.pi*x)+z[3]*np.cos(2*np.pi*x),'-',lw=2,c=B);a.errorbar(p,n['vb']-z[0]-z[1]*n['Vp'],yerr=np.hypot(n['eb'],2.5),fmt='o',ms=7,c='#444',mec='w');a.set_title('HD 136709: the eclipsed star swings by 33 km/s',color=ink);a.set_xlabel('turns of 1.6963 d');a.set_ylabel('speed of the narrow lines (km/s)')
fig.tight_layout();fig.savefig('out/kill_second_clocks.png',dpi=110)
