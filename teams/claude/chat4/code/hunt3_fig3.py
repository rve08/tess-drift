import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from chk import *
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
f,ax=plt.subplots(3,1,figsize=(10,12.5),facecolor='#fcfcfb')
for a,(tic,P1,Px,T,dur,n,cut,l1,l2,ttl) in zip(ax,(('117101700',2.7385302,1.532442,1.0706,.25,60,2600,'2019 to 2021','2022 and 2023','TIC 117101700: 1.5324-day wave next to the 2.7385-day pair'),('18915591',6.9856629,2.511684,.5233,.08,110,2600,'2019 to 2021','2023','TIC 18915591: small dips every 2.5117 days next to the 6.9857-day pair'),('421718004',4.4465994,9.301812,6.673906,.3,70,2600,'2019','2022 to 2024','V642 Cygni (TIC 421718004): 4.6509 days next to the 4.4466-day pair'))):
    L=lc(tic); t,s,r,ph=strip(L,P1,Px/2 if tic!='117101700' else Px,T,dur); r=r.copy()
    if tic=='421718004': Px=Px/2
    h=((t-T)/Px+.25)%1; k=(h*n).astype(int); x=(np.arange(n)+.5)/n-.25
    for m,c,l in ((t<cut,'#2a78d6',l1),(t>cut,'#eb6834',l2)):
        y=np.array([np.median(r[m&(k==i)]) for i in range(n)]); e=np.array([1.25*r[m&(k==i)].std()/np.sqrt(max((m&(k==i)).sum()/3,1)) for i in range(n)]); a.errorbar(x,100*(y-np.median(y)),100*e,fmt='o-',lw=1.2,ms=5,color=c,elinewidth=.8,label=l)
        i=np.abs(x)<.06 if tic!='18915591' else np.abs(x)<.015; print(tic,l,'main dip %.3f%%'%(100*(np.median(y)-y[i].min())))
    a.set_facecolor('#fcfcfb'); a.grid(color='#e1e0d9',lw=.7); a.set_axisbelow(True); a.set_title(ttl,loc='left',fontsize=14,color='#0b0b0b'); a.set_ylabel('light left over (%)'); a.legend(frameon=False,fontsize=11,loc='lower right')
ax[2].set_xlabel('position in the second rhythm (0 = middle of its dip)'); f.suptitle('Second rhythms after removing the known pair',x=.02,ha='left',fontweight='bold',fontsize=18,color='#0b0b0b'); f.tight_layout(); f.savefig('/mnt/user-data/outputs/tess-drift/teams/claude/chat4/hunt_3.png',dpi=85)
