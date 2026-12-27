import sys;sys.path.insert(0,'code')
from quad3 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','xtick.color':'#555','ytick.color':'#555','axes.titlesize':10.5,'axes.titlelocation':'left'})
B,O,ink='#257de0','#e8590c','#222';fig,ax=plt.subplots(3,2,figsize=(12,11));out=[]
for a,t in zip(ax.flat,(309025182,250119205,140328928,273919067,439511833,207137124)):
    s=T_(t);g=GA[t];f=lambda k:float(g[k]);w=np.radians(f('omega_deg'));gr=t in(309025182,439511833);b=s.best(f('P_out_d'),f('P_out_err'),f('e'),f('t_peri_btjd_tcb'),f('t_peri_err'),w,gr);orb=(b[2],f('e'),b[3],w);G,M=shapes(s.x,*orb);C=list(s.base);z=s.y.copy();mod=np.zeros(len(z));tt=np.linspace(s.x.min()-60,s.x.max()+60,900);Gt,Mt=shapes(tt,*orb)
    for p,c in zip(s.pairs,(B,O)):
        k=np.char.startswith(s.k,p);mod+=k*(b[1]['G'+p]*G+b[1].get('M'+p,0)*M);cur=b[1]['G'+p]*Gt+b[1].get('M'+p,0)*Mt;a.plot(2018+(tt-1119.5)/365.25,cur/60,'-',lw=2,c=c)
    X=np.stack(s.base,1);q=np.linalg.lstsq(X/s.e[:,None],(s.y-mod)/s.e,rcond=None)[0];r=s.y-X@q
    for p,c in zip(s.pairs,(B,O)):
        first=1
        for kk in s.kinds:
            if kk[0]!=p:continue
            for S in sorted(set(s.sec)):
                i=(s.k==kk)&(s.sec==S)
                if i.sum()==0:continue
                W=1/s.e[i]**2;m=(r[i]*W).sum()/W.sum();e=W.sum()**-.5;x=2018+(s.x[i].mean()-1119.5)/365.25;a.errorbar(x,m/60,yerr=e/60,fmt='o' if kk[1]=='1' else 's',ms=7 if kk[1]=='1' else 5,c=c,mec='w',mew=.8,label=f'pair {p}, {s.q.P[p]:.3f} d' if first else None);first=0
                out.append((t,kk,S,round(s.x[i].mean(),3),round(m,1),round(e,1),i.sum()))
    a.axhline(0,c='#ddd',lw=.8,zorder=0);a.set_title(f'TIC {t}: outer orbit {b[2]:,.0f} days',color=ink);a.set_ylabel('late (minutes)');lo,hi=a.get_ylim();a.set_ylim(lo,hi+.17*(hi-lo));a.legend(frameon=False,fontsize=9,loc='upper center',ncol=2)
ax[2,0].set_xlabel('year');ax[2,1].set_xlabel('year');fig.tight_layout();fig.savefig('out/quad_laps.png',dpi=105)
w=csv.writer(open('/mnt/user-data/outputs/chat5/quad_laps_times.csv','w'));w.writerow('tic eclipse sector btjd late_s error_s eclipses'.split());w.writerows(out)
