import sys,io,contextlib;sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    from v516c import *
    import v516rv as V
import csv
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B,O,INK,MUT,BG,GR='#257de0','#f47230','#0b0b0b','#52514e','#fcfcfb','#8b8982'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.edgecolor':'#c9c7c0','axes.linewidth':.8,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT})
z=np.load('out/v516_outside.npz');ph,m,er=z['ph'],z['m'],z['e'];G=[]
for r in V.D:
    if r['rv_validity_flag_primary']=='true' and r['rv_validity_flag_secondary']=='true':
        v=[float(r[k]) for k in('radial_velocity_primary','radial_velocity_primary_error','radial_velocity_secondary','radial_velocity_secondary_error')]
        if abs(v[0])<200:G.append((float(r['obs_time_rv'])-1802.5+float(r['obs_time_bary_corr'])/86400e9,*v))
G=np.array(G);pg=((G[:,0]-T0)/P)%1
def vel(h,c,K,g,s,x):
    e=np.hypot(c,h);w=np.arctan2(h,c);M=Mconj(np.pi/2-w,e)+2*np.pi*x;E=kep(M,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return g+s*K*(np.cos(nu+w)+e*np.cos(w))
def heart(h,inc,x):
    ec=ecos(h,.6225);e=np.hypot(ec,h);w=np.arctan2(h,ec);M=Mconj(np.pi/2-w,e)+2*np.pi*x;E=kep(M,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));r=1-e*np.cos(E);si=np.sin(inc);u=nu+w-np.pi/2;return np.stack([np.ones_like(x),(1-3*si**2*np.cos(u)**2)/r**3,(1-si*np.cos(u))/r**2,(1+si*np.cos(u))/r**2,np.cos(nu+w)+e*np.cos(w)],1)
new,old=.344,-.008;x=np.linspace(-.35,.65,800);fig,a=plt.subplots(3,1,figsize=(9.6,13.6),facecolor=BG)
from scipy.optimize import least_squares
sh=lambda q:(q+.35)%1-.35
for h,c,ls,lab in((old,GR,(0,(4,3)),'stretch 0.19, pointing at us (first reading)'),(new,INK,'-','stretch 0.39, seen from the side (new)')):
    inc=np.radians(82 if h>.1 else 87);A=heart(h,inc,ph);q=np.linalg.lstsq(A/er[:,None],m/er,rcond=None)[0];a[0].plot(x,100*heart(h,inc,x)@q,color=c,ls=ls,lw=1.8,label=lab,zorder=3)
    ec=ecos(h,.6225);f=min((least_squares(lambda p:np.minimum(np.abs(np.r_[(G[:,1]-vel(h,ec,p[0],p[2],1,pg)),(G[:,3]-vel(h,ec,p[1],p[2],-1,pg))]),np.abs(np.r_[(G[:,3]-vel(h,ec,p[0],p[2],1,pg)),(G[:,1]-vel(h,ec,p[1],p[2],-1,pg))])),[k,k,-6]) for k in(85,95)),key=lambda f:f.cost).x
    for K,s,cc in((f[0],1,B),(f[1],-1,O)):a[1].plot(x,vel(h,ec,K,f[2],s,x),color=c if h==old else cc,ls=ls,lw=1.8,zorder=2)
    if h==new:F=f;E=ec
a[0].errorbar(sh(ph),100*m,100*er,fmt='o',ms=3.6,color=B,mec=BG,mew=.3,elinewidth=.7,zorder=2);a[0].set_ylabel('Light outside eclipses (%)');a[0].legend(frameon=False,fontsize=11,loc='upper right',title='Orbit',title_fontsize=11,alignment='left');a[0].set_ylim(-.5,.55)
v1=vel(new,E,F[0],F[2],1,pg);v2=vel(new,E,F[1],F[2],-1,pg);k=(G[:,1]-v1)**2+(G[:,3]-v2)**2<=(G[:,3]-v1)**2+(G[:,1]-v2)**2;y1,e1,y2,e2=np.where(k,G[:,1],G[:,3]),np.where(k,G[:,2],G[:,4]),np.where(k,G[:,3],G[:,1]),np.where(k,G[:,4],G[:,2]);a[1].errorbar(sh(pg),y1,e1,fmt='o',ms=7,color=B,mec=BG,zorder=4);a[1].errorbar(sh(pg),y2,e2,fmt='o',ms=7,color=O,mec=BG,zorder=4);a[1].set_ylabel('Speed (km/s)');a[1].text(.64,-104,'grey dashes: first reading',color=MUT,fontsize=11,ha='right')
for ax in a[:2]:ax.set_xlim(-.35,.65);ax.axvline(0,color='#d9d7d0',lw=1,zorder=0);ax.axvline(-.3775,color='#d9d7d0',lw=0);ax.axvline(.6225,color='#d9d7d0',lw=1,zorder=0);ax.set_xlabel('Turns of the pair since the main eclipse')
yr=lambda t:2014+(np.asarray(t,float)+2457000-2456658.5)/365.25
for ty,c,l in(('p',B,'main eclipse'),('s',O,'second eclipse')):
    q=measure(ty,TP[ty],2);ref=np.mean(measure('p',TP['p'],2)[:,2]) if ty=='p' else 0;a[2].errorbar(yr(q[:,1]),(q[:,2]-ref)/60,q[:,3]/60,fmt='o',ms=7,color=c,mec=BG,label=l,zorder=3)
    if ty=='s':w=np.polyfit((q[:,1]-2700)/365.25,q[:,2],1);t=np.linspace(1600,3450,10);a[2].plot(yr(t),np.polyval(w,(t-2700)/365.25)/60,color=INK,lw=1.4,label='orbit turning 0.115° per year',zorder=2)
a[2].plot(yr([1600,3450]),[0,0],color=INK,lw=1.4,zorder=1);a[2].set_ylabel('Eclipse late by (minutes)');a[2].legend(frameon=False,fontsize=11,loc='upper right');a[2].set_xlim(2019.3,2024.3)
for ax,t in zip(a,('1. Light outside the eclipses (TESS): bump where the stars are closest','2. Speeds of both stars (Gaia)','3. The slide of the second eclipse, now explained')):
    ax.set_facecolor(BG);ax.set_title(t,loc='left',fontsize=13,fontweight='bold',pad=9);ax.grid(axis='y',color='#e8e6df',lw=.7);ax.set_axisbelow(True)
    for s in('top','right'):ax.spines[s].set_visible(False)
fig.suptitle('V516 Cam: the orbit is turning after all',x=.02,ha='left',fontsize=19,fontweight='bold',y=.988);fig.text(.02,.953,'Light and speeds both show a longer orbit seen from the side. In that position a slow, normal turn closes the gap.',fontsize=11.8,color=MUT);fig.subplots_adjust(left=.1,right=.975,top=.912,bottom=.05,hspace=.33);fig.savefig('out/puzzle_v516cam.png',dpi=115,facecolor=BG)
