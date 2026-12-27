import sys;sys.path.insert(0,'/home/claude/rv/et');src=open('v548all.py').read().split("if __name__=='__main__':")[0];exec(src)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
ch=np.load('v548_chain.npy');b=ch[ch[:,0].argmin(),1:];P,e_,tp,w3,Om,ci,plx,M,mu,f3=b;si=np.sqrt(1-ci*ci);a_=(M*(P/365.25)**2)**(1/3);yy=lambda x:2014.94+x/365.25
def z3(T): x,q=geo(T,P,e_,tp);return a_*si*(x*np.sin(w3)+q*np.cos(w3))*ST
fig,ax=plt.subplots(2,1,figsize=(8,8.6));T=np.linspace(1350,4300,700);X0=np.c_[np.ones(len(tc)),(tc-2700)/1000]
for y,m,er,co,lab in((e,-mu,ee,'#1f77b4','eclipses of the pair'),(pd,1-mu,pe,'#d95f02','pulses of the third star')):
    k=np.linalg.lstsq(X0/er[:,None],(y-m*z3(tc))/er,rcond=None)[0];ax[0].plot(yy(T),m*z3(T)/60,color=co,lw=1.5);ax[0].errorbar(yy(tc),(y-X0@k)/60,er/60,fmt='o',color=co,ms=5,label=lab)
ax[0].set_ylabel('arrives late (minutes)');ax[0].set_xlabel('year');ax[0].legend(frameon=False,fontsize=9,loc='upper left');ax[0].set_title('V548 Cygni: two clocks on opposite sides of one 5.5-year orbit',fontsize=11,loc='left')
def off(Fv):
    x,q=geo(t,P,e_,tp);u=x*np.cos(w3)-q*np.sin(w3);v=x*np.sin(w3)+q*np.cos(w3);g=(f3/Fv-mu)*a_*plx;return g*(u*np.cos(Om)-v*np.sin(Om)*ci),g*(u*np.sin(Om)+v*np.cos(Om)*ci)
N,E1=off(F);A=np.c_[s,c,yr*s,yr*c]/sig[:,None];k=np.linalg.lstsq(A,(w-plx*pf-(N*c+E1*s))/sig,rcond=None)[0];N1,E2=off(np.ones(len(t)));res=w-plx*pf-(np.c_[s,c,yr*s,yr*c]@k)-(N1*c+E2*s)
dN,dE=(N-N1),(E1-E2);x,q=geo(t,P,e_,tp);u=x*np.cos(w3)-q*np.sin(w3);v=x*np.sin(w3)+q*np.cos(w3);nN=u*np.cos(Om)-v*np.sin(Om)*ci;nE=u*np.sin(Om)+v*np.cos(Om)*ci;R=np.hypot(nN,nE);pr=(nN*c+nE*s)/R;ok=abs(pr)>.35
ax[1].plot(100*(1-F[ok]),res[ok]/pr[ok]/(R[ok]*a_*plx)*100,'o',color='k',ms=5,label='Gaia, single visits');L=np.linspace(0,.52,100);ax[1].plot(100*L,100*f3*(1/(1-L)-1),color='#1f77b4',lw=1.5,label='model: third star gives 20% of the light')
ax[1].set_xlabel('light missing during the visit (%)');ax[1].set_ylabel('light centre shifted towards the third star\n(% of the distance)');ax[1].legend(frameon=False,fontsize=9,loc='upper left')
for q_ in ax: q_.spines[['top','right']].set_visible(False);q_.grid(alpha=.25)
plt.tight_layout();plt.savefig('/mnt/user-data/outputs/chat2/v548cyg.png',dpi=130);print(ok.sum(),(F[ok]<.9).sum())
