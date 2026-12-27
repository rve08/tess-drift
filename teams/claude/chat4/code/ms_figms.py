# picture for more_spectra.md: the two newly seen third stars
import sys; import ctl3; from ctl3 import *; from mpl_toolkits.axes_grid1 import inset_locator as _; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c3c2b7','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e'})
f_,ax=plt.subplots(2,2,figsize=(12.5,9.6),facecolor='#fcfcfb')
def curve(S,E,o,KG): 
    r=[]
    for K in KG:
        b=0
        for vs in sorted({0,ctl3.vsC}):
            for d in range(-15,16,5):
                x,l,_=E.chi(ctl3.base+[(ctl3.T[2],vs,ctl3.g+d-K*o)],True)
                if l[-1]>0: b=max(b,ctl3.b0-x)
        r.append(b)
    return np.array(r)
for i,(tic,sub) in enumerate((('268404844','G 9.1, two stars circling in 3.16 days'),('427240420','G 12.8, two red dwarfs circling in 1.39 days'))):
    ctl3.init(tic,'timing'); S,E,T=ctl3.S,ctl3.E,ctl3.T; KG=np.arange(-60,61,4); r=curve(S,E,S.out,KG); Z=np.array([curve(S,E,S.out[np.random.default_rng(k).permutation(len(S.out))],KG) for k in range(200)]); a=ax[i,0]
    a.fill_between(KG,Z.min(0),Z.max(0),color='#e1e0d9',lw=0,label='same test, visits shuffled (200 times)'); a.plot(KG,r,c='#eb6834',lw=2.2,label='real order of the visits'); a.axvline(0,c='#c3c2b7',lw=1); a.set_xlabel('assumed speed of the third star (km/s), + = against the pair'); a.set_ylabel('how much better the fit gets (chi2)'); a.set_title(f'TIC {tic}: {sub}',loc='left',fontsize=13.5,color='#0b0b0b'); a.legend(frameon=False,fontsize=11,loc='upper left'); a.set_ylim(0,max(r.max(),Z.max())*1.35)
    c=np.load(f'mc3_{tic}.npy'); P,ec,Tp,w,A,K1,vsA,g,KC,vC,vsC,K2,vsB=np.median(c,0); import orb3d; o,L=outer(S.d.t,P,ec,Tp,w); Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-ec*ec)); L3=lambda v:[(T[0],vsA,g-K1*S.sn+Kab*o),(T[2],vsC,v),(T[1],vsB,g+K2*S.sn+Kab*o)]; x,l,_=E.chi(L3(vC-KC*o),True); d=S.d; W_=d.w[:,None]*S.W; B=lambda T_,v_,v:TT[T_][1]*(rot(d.f,v_) if v_>1 else 1.)*np.exp(-2j*np.pi*np.atleast_1d(v)[:,None]*d.f/V); m=L3(vC-KC*o); Y=d.F-l[0]*B(*m[0])-l[2]*B(*m[2]); od=np.argsort(o); R=[]
    for G in np.array_split(od,6):
        q=np.arange(-60,60.1,1.); cc=np.array([sum((W_[j]*np.abs(Y[j]-l[1]*B(T[2],vsC,vC+z)[0])**2).sum() for j in G) for z in q]); k=int(np.clip(cc.argmin(),3,len(q)-4)); p=np.polyfit(q[k-3:k+4],cc[k-3:k+4],2); R.append((o[G].mean()*Kab,-p[1]/2/p[0],1/np.sqrt(max(p[0],1e-6))))
    R=np.array(R); print(tic,np.round(R,1)); a=ax[i,1]; k=np.array([o.min(),o.max()]); a.axhline(0,c='#c3c2b7',lw=1); a.plot(k*Kab,-KC*k,c='#898781',lw=2,label='opposite motion, best fit'); a.errorbar(R[:,0],R[:,1],R[:,2],fmt='o',c='#eb6834',ms=9,label='third star, about 5 visits per point'); a.set_xlabel('speed of the pair (km/s)'); a.set_ylabel('speed of the third star (km/s)'); a.set_title('The third star moves the other way',loc='left',fontsize=13.5,color='#0b0b0b'); a.legend(frameon=False,fontsize=11,loc='upper right'); a.set_ylim(min((R[:,1]-R[:,2]).min(),-KC*k[1])-6,(R[:,1]+R[:,2]).max()+16)
for a in ax.flat: a.set_facecolor('#fcfcfb'); a.grid(color='#e1e0d9',lw=.7); a.set_axisbelow(True)
f_.suptitle("Two hidden third stars seen in Gaia's spectra",x=.02,ha='left',fontweight='bold',fontsize=18,color='#0b0b0b'); f_.tight_layout(); f_.savefig('/mnt/user-data/outputs/tess-drift/teams/claude/chat4/more_spectra.png',dpi=85)
