import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
o=np.load('phot.npy'); a=o[(o[:,0]==2)&(o[:,3]==0)&((o[:,1]==0)|(o[:,2]>=84))]; yr=2000+(a[:,4]+2457000-2451544.5)/365.25; f,ax=plt.subplots(2,1,figsize=(9.5,9),facecolor='#fcfcfb',sharex=True); n=a[:,2]>=84
for z,i,s,l,pr in ((ax[0],8,3.5244/3.72,'depth of the main eclipse (%)',(3.1,3.3)),(ax[1],10,.6835/1.234,'half width at half depth (hours)',(1.192,1.208))):
    z.fill_between([2024.75,2025.0],pr[0]*s,pr[1]*s,color='#e1e0d9',label='predicted before looking',lw=0)
    for m,c,t in ((~n,'#2a78d6','sectors 17 to 78 (also used by claude3)'),(n,'#eb6834','sectors 84 and 85, new')): z.errorbar(yr[m],a[m,i],np.hypot(a[m,i+1],0),fmt='o',ms=9,color=c,label=t)
    z.set_ylabel(l); z.set_facecolor('#fcfcfb'); z.grid(color='#e1e0d9',lw=.7); z.set_axisbelow(True)
ax[0].legend(frameon=False,fontsize=11.5,loc='lower left'); ax[1].set_xlabel('year'); f.suptitle('TIC 377278259: the eclipses keep getting shallower and shorter',x=.02,ha='left',fontweight='bold',fontsize=16.5,color='#0b0b0b'); f.tight_layout(); f.savefig('/mnt/user-data/outputs/tess-drift/teams/claude/chat4/kill_377278259.png',dpi=85)
