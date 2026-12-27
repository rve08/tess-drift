
import os
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import csv,json,numpy as np,datetime as dt,matplotlib.pyplot as plt
g='5404908173836312448';W='/home/claude/rv/le/';F=lambda r,k:float(r[k]) if r.get(k) not in(None,'','NaN') else np.nan
Q=[r for r in csv.DictReader(l for l in open(W+f'as/{g}.csv') if l[0]!='#') if r['detected'] in('1','True') and r['quality'] in('0','1','G')];ap=[r['aperture'] for r in Q];A0=max(set(ap),key=ap.count);Q=[r for r in Q if r['aperture']==A0]
t=np.array([float(r['bjd'])-2457000 for r in Q]);y=10**(-.4*np.array([float(r['mag']) for r in Q]));bd=np.array([r['band'] for r in Q]);cam=np.array([r['camera'] for r in Q]);c=np.array([a+b+r['field'] for a,b,r in zip(cam,bd,Q)]);O=[]
P0,T0=581.18,4612.06;x=((t-T0)/P0+.5)%1-.5;out_=abs(x*P0)>45
for q in set(c):
    i=np.where(c==q)[0]
    if (out_[i]).sum()<40: continue
    f=y[i]/np.median(y[i][out_[i]]);n=np.round(t[i]).astype(int)
    for m in np.unique(n): j=n==m;O.append((t[i][j].mean(),np.median(f[j]),{'V':0,'g':1}[bd[i][0]]))
O=np.array(sorted(O));G=np.array(sorted((F(r,'g_obs_time')-1802.5,F(r,'g_flux'),F(r,'bp_flux'),F(r,'rp_flux')) for r in csv.DictReader(open(W+f'gp/{g}.csv')) if F(r,'g_flux_over_error')>200));px=lambda t,P,T:(((t-T)/P+.5)%1-.5)*P
k=abs(px(G[:,0],P0,T0))>45;G[:,1:]/=np.nanmedian(G[k,1:],0)
# lap: the one that makes the light of all eclipses fall on one curve
at=np.r_[O[:,0],G[:,0]];af=np.r_[O[:,1],G[:,1]];ad=np.r_[O[:,2]*0,G[:,0]*0+1]
def disp(P):
    z=px(at,P,T0);k=abs(z)<45;b=np.round(z[k]/2.5);s=0;n=0
    for u in np.unique(b): v=af[k][b==u]; s+=np.sum(abs(v-np.median(v)));n+=len(v)
    return s/n
Ps=np.arange(560,602,.1);D=np.array([disp(p) for p in Ps]);P=Ps[D.argmin()];rng=np.random.default_rng(1);print('lap from the shape alone %.1f; Gaia orbit 581.5 +- 2.8; spread'%P,D.min().round(4),np.median(D).round(4),'laps within 10%% of best: %.1f-%.1f'%(Ps[D<D.min()*1.1].min(),Ps[D<D.min()*1.1].max()))
z=px(at,P,T0);e=np.arange(-50,50,3.);m=np.array([np.median(af[(z>=a)&(z<a+3)]) if ((z>=a)&(z<a+3)).sum() else np.nan for a in e]);print([(int(a+1.5),round(float(v),2)) for a,v in zip(e,m)])
h=np.where(1-m>.16)[0];mid=(e[h[0]]+e[h[-1]]+3)/2;L=e[h[-1]]+3-e[h[0]];print('half-depth from %.1f to %.1f, mid %.1f, length %.1f d, deepest %.2f'%(e[h[0]],e[h[-1]]+3,mid,L,np.nanmin(m)))
Tm=T0+mid;d=lambda b:(dt.datetime(2014,12,8,12)+dt.timedelta(days=float(b))).strftime('%Y-%m-%d')
for n in range(-6,3):
    a=Tm+n*P;kk=abs(at-a)<L/2;print('eclipse',d(a),'BTJD %.1f'%a,'points inside',kk.sum(),'median light',np.round(np.median(af[kk]),2) if kk.sum() else '')
print('next: from',d(Tm-L/2),'to',d(Tm+L/2));inn=abs(px(G[:,0],P,Tm))<L/2+3;print('Gaia inside',[(round(float(a),1),*[round(float(v),3) for v in b]) for a,b in zip(px(G[inn,0],P,Tm),G[inn,1:])])
for band,n in((0,'V'),(1,'g')): kk=(O[:,2]==band)&(abs(px(O[:,0],P,Tm))<L/2-3);print(n,'inside',kk.sum(),np.median(O[kk,1]).round(3))
s2=((O[:,0]-Tm)/P)%1;print('second eclipse? light by phase',[(round(a,3),round(float(np.median(O[(s2>=a)&(s2<a+.05),1])),3)) for a in np.arange(0,1,.05)])
apply_figure_style(sizes=(11,10,9));fig,ax=plt.subplots(1,2,figsize=(12.8,4.6),layout='constrained',width_ratios=[1.5,1])
a=ax[0];yr=lambda b:2014.94+b/365.25;a.plot(yr(O[O[:,2]==0,0]),100*O[O[:,2]==0,1],'.',ms=4,color='#9a7a2f',label='ASAS-SN, V');a.plot(yr(O[O[:,2]==1,0]),100*O[O[:,2]==1,1],'.',ms=4,color='#6d7480',label='ASAS-SN, g');a.plot(yr(G[:,0]),100*G[:,1],'D',ms=5,color='#c2571a',mec='white',mew=.5,label='Gaia')
for n in range(-8,1): a.axvspan(yr(Tm+n*P-L/2),yr(Tm+n*P+L/2),color='#cfe0f3',zorder=0,lw=0)
a.set(ylim=(40,125),xlim=(2013.6,2028),xlabel='Year',ylabel='Brightness (%)',title='TIC 135917659 fades for weeks, every 19 months');a.legend(loc='upper left',ncols=3)
b=ax[1];z=px(O[:,0],P,Tm)
for n,col,mk in zip(range(-8,1),['#1f5fa8','#7a3b9a','#2f7d6b','#b0413e','#8a6d1f','#3b3f46','#5b8fd1','#c77fb0','#77a86a'],'osv^Dphd*'):
    kk=(abs(O[:,0]-(Tm+n*P))<45)
    if (kk&(abs(z)<L/2)).sum()>2: b.plot(z[kk],100*O[kk,1],mk,ms=5,color=col,label=d(Tm+n*P)[:7])
kk=abs(px(G[:,0],P,Tm))<45;b.plot(px(G[kk,0],P,Tm),100*G[kk,1],'D',ms=6.5,color='#c2571a',mec='white',label='Gaia');b.set(xlabel='Days from mid-eclipse',ylabel='Brightness (%)',title='Each eclipse lasts about a month',ylim=(40,128),xlim=(-45,45));b.legend(loc='upper center',ncols=4)
for q,l in zip(ax,'ab'): panel_letter(q,l)
# Shows: TIC 135917659: two scatter plots of brightness, against year and against days from mid-eclipse, from ASAS-SN and Gaia. Weeks-long fadings return on one 581-day clock.
# Methods:
# 1. ASAS-SN nights in V and g, each camera divided by its own light outside the eclipses.
# 2. Gaia DR4 brightness points divided by their median outside the eclipses.
# 3. The lap is the one for which all eclipses fall best on one curve; Gaia's orbit was not used for it.
# 4. Bands on the left: eclipse length at half depth, repeated with that lap.
os.chdir('/home/claude/results');fig.savefig('long_eclipse_135917659.png',dpi=160);check_figure(fig,'long_eclipse_135917659.png',final_width_in=13,min_pt=8);plt.close(fig)
