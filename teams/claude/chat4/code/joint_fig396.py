# Speeds per visit (star A) and per group of visits (star C) from the split spectra; figure with the eclipse delays. Curve = eclipse times + spectra fit.
import sys,os; from ext import *; from t3 import S396; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'/home/claude/work/j3'); cwd=os.getcwd(); os.chdir('/home/claude/work/j3'); import orb; os.chdir(cwd)
O=np.load('f2_396_both_out.npy'); P,e,w,Tp,A,_,Kab,KC=np.median(O[:,:8],0); X=np.load('f2_396_both.npy'); m=np.median(X,0); K1,vs,vA,kap,vD,KC,vC=m[7:14]; w=np.radians(w)
S=S396('396486931'); d=S.d; W_=d.w[:,None]*S.W; o,L=outer(d.t,P,e,Tp,w); ph=((d.t-A*L/86400-S.c['T0'])/S.c['Pin'])%1; sn=np.sin(2*np.pi*ph); mod=vA+Kab*o-K1*sn
B=lambda T,v_,v:TT[T][1]*(rot(d.f,v_) if v_>1 else 1.)*np.exp(-2j*np.pi*np.atleast_1d(v)[:,None]*d.f/V)
x,l,_=E_=Ext(S).chi([(6587,vs,mod),(5182,7,S.vD(kap,vD)),(4912,0,vC-KC*o)],True); a=l[0]*B(6587,vs,mod); D=l[1]*B(5182,7,S.vD(kap,vD)); cc=l[2]*B(4912,0,vC-KC*o)
def fit1(idx,Y,T,v_,li,base):       # one common speed shift for the visits idx relative to base
    g=np.arange(-40,40.1,.5); c=np.array([sum((W_[j]*np.abs(Y[j]-li*B(T,v_,base[j]+z)[0])**2).sum() for j in idx) for z in g]); k=int(np.clip(c.argmin(),3,len(g)-4)); p=np.polyfit(g[k-3:k+4],c[k-3:k+4],2); return -p[1]/2/p[0],1/np.sqrt(p[0])
ra=np.array([fit1([j],d.F-D-cc,6587,vs,l[0],mod) for j in range(len(d.t))]); print('star A minus model: rms %.2f km/s, median error %.2f'%(ra[:,0].std(),np.median(ra[:,1])))
pub=d.v-(np.median(d.v-mod)+mod); print('Gaia published minus same model: rms %.2f'%pub.std())
q=((d.t-Tp)/P+.5)%1-.5; od=np.argsort(o); G=np.array_split(od,6); rc=[]
for g in G: z=fit1(g,d.F-D-a,4912,0,l[2],np.full(len(d.t),vC)); rc.append((o[g].mean(),*z)); print('group of %d visits, orbit shape %.2f: star C %+.1f +- %.1f, model %+.1f'%(len(g),o[g].mean(),*z,-KC*o[g].mean()))
rc=np.array(rc); xx=np.linspace(-.5,.5,500); oo,LL=outer(Tp+xx*P,P,e,Tp,w)
_,Lt=outer(orb.t,P,e,Tp,w); st=np.hypot(orb.e0,np.where(orb.ty,3,1.4)); DD=np.c_[np.ones(len(orb.t)),(orb.t-2700)/1000,orb.ty*1.]/st[:,None]; c=np.linalg.lstsq(DD,(orb.y-A*Lt)/st,rcond=None)[0]; yy=orb.y-DD@c*st; pt=((orb.t-Tp)/P+.5)%1-.5
plt.rcParams.update({'font.size':14,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
f,ax=plt.subplots(3,1,figsize=(9.5,13.5),facecolor='#fcfcfb')
for z in ax: z.set_facecolor('#fcfcfb'); z.grid(color='#e1e0d9',lw=.8); z.set_axisbelow(True)
ax[0].plot(xx,A*LL,c='#898781',lw=2,label='one shared orbit'); p=~orb.ty; ax[0].errorbar(pt[p],yy[p],orb.e0[p],fmt='o',c='#2a78d6',ms=8,label='deeper eclipses'); ax[0].errorbar(pt[~p],yy[~p],orb.e0[~p],fmt='o',c='#2a78d6',mfc='#fcfcfb',ms=7,label='shallower eclipses'); ax[0].set_title('When the eclipses arrive (TESS)',loc='left'); ax[0].set_ylabel('seconds late (+) or early (−)')
ax[1].plot(xx,Kab*oo,c='#898781',lw=2,label='predicted from the shared orbit'); ax[1].errorbar(q,ra[:,0]+Kab*o,ra[:,1],fmt='o',c='#2a78d6',ms=7,label="the pair, one Gaia visit each"); ax[1].set_title("How the pair moves (Gaia's spectra, 1-day circling removed)",loc='left'); ax[1].set_ylabel('km/s away (+) or toward (−)'); ax[1].set_xlabel(f'Position in the {P:.0f}-day orbit (0 = closest approach)')
k=np.array([o.min()-.1,o.max()+.1]); ax[2].plot(k*Kab,-KC*k,c='#898781',lw=2,label='opposite motion, best fit'); ax[2].errorbar(rc[:,0]*Kab,rc[:,1],rc[:,2],fmt='o',c='#eb6834',ms=9,label='third star, 5 or 6 visits per point'); ax[2].axhline(0,c='#c3c2b7',lw=1); ax[2].set_title('The third star moves the other way',loc='left'); ax[2].set_xlabel('speed of the pair, km/s'); ax[2].set_ylabel('speed of the third star, km/s')
for z in ax: z.legend(frameon=False,fontsize=12,loc='best')
f.suptitle('TIC 396486931: one 582-day orbit in three measurements',x=.02,ha='left',fontweight='bold',fontsize=18); f.tight_layout(); f.savefig('joint_396486931.png',dpi=90)
MA=1.4; from scipy.optimize import brentq; ff=1.0361e-7*K1**3*S.c['Pin']; print('B for A=1.3/1.4/1.5:',[round(brentq(lambda b:b**3/(a_+b)**2-ff,.01,3),3) for a_ in (1.3,1.4,1.5)],'R_A sin i',vs*S.c['Pin']*86400/2/np.pi/695700,'light',np.round(l,3))
s3=O[:,9]; print('sin i outer if M_AB=1.75:',np.percentile((np.minimum(s3/1.75,1))**(1/3),[2.5,16,50]),'fraction above 1: %.2f'%(s3>1.75).mean())
