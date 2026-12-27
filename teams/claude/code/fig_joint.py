import json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,sys;sys.path.insert(0,'claude');import joint as J
d=json.load(open('data/joint.json'));q,j=d['q'],d['j'];q,c,C,R=J.fit('joint',j,q0=q);P,e,Tp,w=q
L,F=J.parts(q);x=(J.tt-J.tt.mean())/1000;y=J.oc-np.c_[np.ones_like(x),x,J.sec*1.]@C[0][:3];v=J.v-C[1][0]
g=np.linspace(-.5,1.0,1500);t0=J.tt,J.tv;J.tt=J.tv=Tp+g*P;a,b=J.parts(q);J.tt,J.tv=t0
ph=lambda t:((t-Tp)/P+.5)%1-.5
plt.rcParams.update({'font.size':15,'axes.edgecolor':'#c3c2b7','text.color':'#0b0b0b','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e','axes.spines.top':False,'axes.spines.right':False})
f,A=plt.subplots(2,1,figsize=(10,10),sharex=True,facecolor='#fcfcfb')
for ax,t,Y,E,m,k,col,lab,ti in((A[0],J.tt,y,J.oe,a,C[0][3],'#2a78d6','Eclipses late (+) or early (−), seconds','When the eclipses arrive (TESS)'),(A[1],J.tv,v,J.ve,b,C[1][1],'#eb6834','Speed toward (−) or away (+), km/s','How fast the third star moves (Gaia)')):
    ax.set_facecolor('#fcfcfb');ax.plot(g,k*m,c='#898781',lw=2,zorder=1,label='one shared orbit')
    p=ph(t);p2=np.r_[p,p+1];s=p2<=1;ax.errorbar(p2[s],np.r_[Y,Y][s],np.r_[E,E][s],fmt='o',ms=8,mfc=col,mec='#fcfcfb',mew=1.2,ecolor=col,elinewidth=1.3,label='measurements',zorder=2)
    ax.grid(color='#e1e0d9',lw=.8);ax.set_axisbelow(True);ax.set_ylabel(lab);ax.set_title(ti,loc='left',fontsize=17);ax.legend(frameon=False,loc='lower right',bbox_to_anchor=(1.01,.985),ncol=2,fontsize=13)
A[1].set_xlabel(f'Position in the {P:.0f}-day orbit (0 and 1 = closest approach; half the orbit is repeated)');A[1].set_xlim(-.5,1)
f.suptitle('TIC 32000625: two measurements, one 750-day orbit',x=.02,ha='left',fontsize=20,fontweight='bold');f.tight_layout();f.savefig('/mnt/user-data/outputs/tess-drift/teams/claude/orbit_32000625.png',dpi=90)
