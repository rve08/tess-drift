
import os
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import json,pickle,numpy as np,matplotlib.pyplot as plt
D='/home/claude/rv/we/';apply_figure_style(sizes=(11,10,9));fig,ax=plt.subplots(2,3,figsize=(12.8,7.2),layout='constrained');ax=ax.ravel()
def pan(a,t,ti,w,skip=()):
    R=pickle.load(open(D+f'res_{t}.pkl','rb'));gap=1.15*(max(1-v['yy'].min() for v in R['W']))+.05
    for v in R['W']:
        if v['S'] in skip: continue
        x=v['t']-v['c'];z=v['z'];f=v['y']/(z[0]+z[1]*x+z[2]*x*x);o=-gap if v['kind'] else 0;k=abs(x)<w;a.plot(x[k]*24,100*(f[k]+o),'.',ms=2.6,color='#7a3b9a' if v['kind'] else '#1f5fa8');i=np.argsort(x[k]);xx=x[k][i]*24;mm=100*(v['yy'][k][i]+o);mm=np.where(np.r_[False,np.diff(xx)>1.2],np.nan,mm);a.plot(xx,mm,color='#c2571a',lw=1)
    a.text(-w*24*.97,102.0,'one eclipse',color='#1f5fa8',fontsize=9,va='bottom');a.text(-w*24*.97,102-100*gap,'the other (shifted down)',color='#7a3b9a',fontsize=9,va='bottom');a.text(w*24*.97,102.0,'orange: model',color='#a3470f',fontsize=9,va='bottom',ha='right');a.set(title=ti,xlabel='Hours from the expected middle',ylabel='Brightness (%)');a.margins(.04);l=a.get_ylim();a.set_ylim(l[0],l[1]+3)
pan(ax[0],'394277090','TIC 394277090: 1.55 and 1.03 Suns',.55);pan(ax[1],'357031563','TIC 357031563: 1.24 and 0.76 Suns',.55);pan(ax[2],'287996698','TIC 287996698: 1.66 and 1.02 Suns',.5);pan(ax[3],'143149326','TIC 143149326: 1.8 and 0.70 Suns',.45);pan(ax[4],'107947020','TIC 107947020: 2.1 and 1.9 Suns',.6)
T='394277090 357031563 287996698 283270571 196433833 143149326 9825807 283027405 107947020 100527598 400590337'.split();a=ax[5];X=[];Y=[];E=[]
for t in T:
    w=json.load(open(D+f'w_{t}.json'));k=w['K1_true'];s=w['K1_seen'];r=s[0]/k[0];e=r*np.hypot((k[2]-k[1])/2/k[0],(s[2]-s[1])/2/s[0]);X.append(100*w['lG'][0]);Y.append(r);E.append(e);print(t,round(X[-1],1),round(r,3),'+-%.3f'%e,'sigma below 1: %.1f'%((1-r)/e))
a.axhline(1,color='#6b6b6b',lw=1,ls='--');a.errorbar(X,Y,E,fmt='o',ms=5,color='#1f5fa8',lw=1);a.set(xlabel='Share of the light from the second star (%)',ylabel='Measured swing / true swing',title='Gaia\'s speeds are too small when the partner is bright',ylim=(.25,1.12));a.margins(x=.06);a.text(39,1.015,'no blending',ha='right',va='bottom',color='#5c5c5c',fontsize=9)
for q,l in zip(ax,'abcdef'): panel_letter(q,l)
# Shows: Long orbits weighed: five panels with brightness against hours from mid-eclipse for both eclipses of five stars with the fitted model, and measured over true swing against light share for 11 stars; it falls to 0.39.
# Methods:
# 1. TESS raw light in 10 to 30-minute steps, divided by a curve through the light outside the eclipse.
# 2. One model per star fitted to eclipses, Gaia speeds and Gaia positions together (orange lines).
# 3. Weights from the bright star's distance, brightness and temperature, the eclipse shapes and the light path in Gaia's positions.
# 4. True swing: what that light path and the light share ask for; measured swing: fit to Gaia's speeds. Bars: 68% ranges.
os.chdir('/home/claude/results');fig.savefig('weigh_long_eclipses.png',dpi=160);check_figure(fig,'weigh_long_eclipses.png',final_width_in=13,min_pt=8);plt.close(fig)
