import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/a329.py').read().split("if __name__=='__main__':")[0])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
W=pickle.load(open('w329.pkl','rb'));fig,ax=plt.subplots(2,1,figsize=(8,9));cA,cB='#d95f02','#1f77b4';cr={z['s']:z['c'] for z in Z}
Yg=np.linspace(2013,2031.5,150)
for w,a,co,nm in(('A',0,cA,'pair A'),('B',1,cB,'pair B')):
    rs=p[a];k,l1,l2=p[2+3*a:5+3*a];r1=rs/(1+k);d=[100*l1*lost(np.array([0.]),np.cos(np.radians(tilt(w,y))),r1,rs-r1,PA if w=='A' else PB)[0][0] for y in Yg];ax[0].plot(Yg,d,color=co,lw=1.5);ax[0].plot(Yg[Yg>2026.3],np.array(d)[Yg>2026.3],color='w',lw=2,ls=(0,(2,3)))
    s=[q[1] for q in W if q[0].startswith('raw')];x=[2014.94+W['raw light (SAP)',q][0]/365.25 for q in s];ax[0].errorbar(x,[100*W['raw light (SAP)',q][1][2*a]/cr[q] for q in s],[100*W['raw light (SAP)',q][2][2*a]/cr[q] for q in s],fmt='o',color=co,ms=6,label=nm+', TESS')
As={'B':([2017.5,2019.5,2021.5,2023.5,2025.7],[2.06,2.39,2.84,3.82,4.44],[.21,.14,.19,.19,.15]),'A':([2017.5,2019.5,2021.5,2023.5,2025.7],[.47,.57,1.05,1.56,2.02],[.20,.17,.15,.22,.16])}
for w,co in(('A',cA),('B',cB)): ax[0].errorbar(*As[w][:2],As[w][2],fmt='s',mfc='none',color=co,ms=6,label=f'pair {w}, ASAS-SN (green light)')
ax[0].set_ylim(-.3,7);ax[0].set_ylabel('light lost in the main eclipse (%)');ax[0].legend(frameon=False,fontsize=9,loc='upper left');ax[0].set_title('TIC 329089161: both eclipsing pairs are tipping towards us',fontsize=11,loc='left')
D=[pickle.load(open('t329.pkl','rb'))]
for i,(col,lab) in {0:('#bbb','April 2019'),2:('#d9a300','May 2021'),4:('#d95f02','May 2023'),6:('#7a0177','February 2026')}.items():
    z=Z[i];q=p[2:];A=np.zeros(len(z['t']));B1,B2=lost((z['t']-TB-z['dB'])/PB,q[6+n+i],p[1]/(1+q[3]),p[1]-p[1]/(1+q[3]),PB);mB=-(q[4]*B1+q[5]*B2);mB=mB-z['Q']@(z['Q'].T@mB);A1,A2=lost((z['t']-TA-z['dA'])/PA,q[6+i],p[0]/(1+q[0]),p[0]-p[0]/(1+q[0]),PA);mA=-(q[1]*A1+q[2]*A2);off=mA-(mA-z['Q']@(z['Q'].T@mA))
    x=((z['t']-TA-z['dA'])/PA+.5)%1-.5;x=x*PA*24;v=100*(z['y']/z['c']-mB+off);k=abs(x)<4;b=np.arange(-4,4.01,.4);j=np.digitize(x[k],b);ax[1].plot([x[k][j==m].mean() for m in range(1,len(b)) if (j==m).any()],[np.median(v[k][j==m]) for m in range(1,len(b)) if (j==m).any()],'o-',color=col,ms=4,lw=1.2,label=lab)
ax[1].set_xlabel('hours from the middle of the main eclipse of pair A');ax[1].set_ylabel('change in light (%)');ax[1].legend(frameon=False,fontsize=9,loc='lower left')
ax[1].set_title('Pair A: from almost nothing to a clear eclipse in seven years',fontsize=11,loc='left')
for q in ax: q.spines[['top','right']].set_visible(False);q.grid(alpha=.25)
plt.tight_layout();plt.savefig('/mnt/user-data/outputs/chat2/kill_329089161.png',dpi=125)
