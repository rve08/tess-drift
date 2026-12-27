import sys;sys.path.insert(0,'code')
import numpy as np,pickle,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from gfold import rd
import tce_lc as L
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#999','xtick.color':'#555','ytick.color':'#555','axes.titlesize':10.5,'axes.titlelocation':'left'})
B,O='#257de0','#e8590c';ink='#222'
fig,ax=plt.subplots(2,2,figsize=(12,8))
D=pickle.load(open('out/t933c.pkl','rb'));R=pickle.load(open('out/t933t.pkl','rb'))
T,f=D[33][:2];a=ax[0,0];k=slice(None);a.plot(T,100*f,'.',ms=2.2,c='#8a8a8a')
for n,c in(('A main',B),('B main',O)):
    PA,TA,sA,PB,TB,sB=np.load('out/t933.npy');P,T0=(PA,TA) if n[0]=='A' else (PB,TB)
    for q in range(-700,0):
        x=T0+q*P
        if T[0]<x<T[-1] and np.min(abs(T-x))<.1:a.plot([x],[103.2],'v',c=c,ms=8,label=('pair A, 8.556 d' if n[0]=='A' else 'pair B, 5.280 d'))
h,l=a.get_legend_handles_labels();u=dict(zip(l,h));a.legend(u.values(),u.keys(),loc='lower center',ncol=2,frameon=False,title='predicted from 2025-2026 data');a.set_ylim(84.5,104.5);a.set_title('TIC 93373156, December 2020: every dip came where predicted',color=ink);a.set_xlabel('days (BJD - 2,457,000)');a.set_ylabel('light (%)')
a=ax[0,1]
for i,(n,c) in enumerate((('A main',B),('B main',O))):
    q=R[n][0];T0s={r[0]:0 for r in q}
    P,T0=np.polyfit(q[:,1],q[:,2],1);X=[];Y=[]
    for s,v in D.items():
        for r in q[q[:,0]==s]:
            k=abs(v[0]-r[2])<.25;X.append((v[0][k]-T0-r[1]*P)*24);Y.append(v[1][k])
    for s in(98,107):
        d=np.load(f'lc4/93373156_{s}.npz')
        for r in q[q[:,0]==s]:
            k=abs(d['t']-r[2])<.25;y=d['f'][k]/np.median(d['f'][k]);t=d['t'][k];m=len(t)//5;X.append((t[:m*5].reshape(m,5).mean(1)-T0-r[1]*P)*24);Y.append(np.nanmean(y[:m*5].reshape(m,5),1))
    X,Y=np.concatenate(X),np.concatenate(Y);b=np.arange(-5,5.01,.2);j=np.digitize(X,b);cx=(b[:-1]+b[1:])/2;m=np.array([np.nanmedian(Y[j==z]) for z in range(1,len(b))]);m/=np.nanmedian(np.r_[m[:10],m[-10:]]);a.plot(X,100*Y-14*i,'.',ms=1.5,c='#cfcfcf');a.plot(cx,100*m-14*i,'-',lw=2,c=c);a.text(-4.9,102-14*i,'pair %s, %d eclipses 2018-2026'%(n[0],len(q)),color=ink)
a.set_ylim(74,106);a.set_title('Same star, both main eclipses folded',color=ink);a.set_xlabel('hours from mid-eclipse');a.set_ylabel('light (%), B moved down 14')
a=ax[1,0];z=np.load('out/p158.npz');ph,y,m,cx,f0=z['ph'],100*z['y'],z['m'],z['cx'],float(z['x0'])
xw=lambda p:(p+.25)%1-.25
a.axvspan(-.04,.04,color='#eef3fb',lw=0);a.axvspan(.46,.54,color='#eef3fb',lw=0);a.plot(xw(ph),y,'o',ms=6,c=B,mec='w',mew=.8);a.axhline(100,c='#ccc',lw=.8,zorder=0);a.set_xlim(-.25,.75);a.set_ylim(62,118)
a.text(0,117.5,'eclipse times\nfrom TESS',ha='center',va='top',color=ink,fontsize=9);a.text(.5,117.5,'eclipse times\nfrom TESS',ha='center',va='top',color=ink,fontsize=9)
a.set_title('Red dwarf beside TIC 158635832: Gaia brightness on the 0.8049 d clock',color=ink);a.set_xlabel('turns of 0.8049 d');a.set_ylabel('Gaia brightness of the dwarf (%)')
a=ax[1,1];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import j1612 as J
b=np.load('out/j1612.npy');yr=(J.T-2600)/365.25+2023.1+0 if False else 2000+(J.T+7000-1544.5)/365.25
r1,r2,z1,z2=J.tm(b,J.d2,0,0);P,ec,Tp,w=np.exp(b[0]),b[1],b[2]*np.exp(b[0]),b[3];tt=np.linspace(1640,3600,300);Y=lambda t:2018+(np.asarray(t)-1119.5)/365.25
for d,z,c,n,e in((J.d1,z1,B,'pair 1, 0.566 d',J.e1),(J.d2,z2,O,'second wave, 0.270 d',J.e2)):
    r=d-z[0]-z[1]*(J.T-2600)/1000;a.plot(Y(tt),z[2]*J.g_(tt,P,ec,Tp,w),'-',lw=2,c=c);a.errorbar(Y(J.T),r,yerr=np.hypot(e,40 if c==B else 60),fmt='o',ms=8,c=c,mec='w',mew=1,elinewidth=1.2)
a.axhline(0,c='#ccc',lw=.8,zorder=0);a.set_title('TIC 161287859: one outer orbit fitted to both clocks and Gaia positions',color=ink);a.set_ylabel('late (seconds), steady part removed');a.set_xlabel('year')
a.set_ylim(-780,680);a.text(2020.55,590,'second wave, 0.270 d',color=ink);a.text(2020.55,-330,'pair 1, 0.566 d',color=ink)
fig.tight_layout();fig.savefig('out/tce_mining.png',dpi=110)
