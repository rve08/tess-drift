import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/c557b.py').read().split('# Gaia brightness of both stars')[0])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(8,9.5),gridspec_kw=dict(height_ratios=[1,1.35]))
for half,tt,co,lab in((0,T0,'#1f77b4','main eclipse'),(.5,T0,'#d95f02','second eclipse')):
    ph,r=fold(P,tt,half);b=np.arange(-4,4.01,.12);m=[np.mean(r[(ph>=a)&(ph<a+.12)&(abs(r)<.006)]) for a in b[:-1]];ax[0].plot(b[:-1]+.06,100*np.array(m),'o-',ms=3.5,lw=1,color=co,label=lab)
ax[0].axvline(0,color='#999',lw=.8,ls=':');ax[0].set_xlabel('hours from the expected middle (exactly half an orbit apart)');ax[0].set_ylabel('change in light (%)');ax[0].legend(frameon=False,fontsize=9);ax[0].set_title('The hidden pair: 31 TESS sectors folded on 7.6117 days',fontsize=11,loc='left')
O=pos(0,T0+.0077);S=sky(O);w=S[:,2]**2;m=np.average(S[:,:2],0,weights=w)/gg+nb*sh;bs=np.array([np.average(S[j,:2],0,weights=w[j])/gg+nb*sh for j in rng.integers(0,len(S),(1000,len(S)))]);e=bs.std(0)
x=S[:,:2]/gg+nb*sh;a=ax[1];a.plot(x[:,0],x[:,1],'o',color='#bbb',ms=4,label='single sectors');a.errorbar(m[0],m[1],xerr=2*e[0],yerr=2*e[1],fmt='o',color='#1f77b4',ms=7,capsize=3,label='all sectors (2 sigma)')
a.plot(0,0,'*',ms=22,color='#d9a300');a.annotate('magnetic star\n(9.7 mag)',(0,0),(-.45,.25),fontsize=9,ha='left');a.plot(*nb,'*',ms=12,color='k');a.annotate('faint neighbour\n(13.2 mag)',nb,(4.3,nb[1]-.35),fontsize=9)
a.set_xlim(5,-6.5);a.set_ylim(-8,2.6);a.set_aspect('equal');a.set_xlabel('arcseconds east');a.set_ylabel('arcseconds north');a.legend(frameon=False,fontsize=9,loc='upper left');a.set_title('Which star dims? Position from the shift of the light centre',fontsize=11,loc='left')
for q in ax: q.spines[['top','right']].set_visible(False);q.grid(alpha=.25)
plt.tight_layout();plt.savefig('/mnt/user-data/outputs/chat2/kill_55746262.png',dpi=125);print(m,e)
