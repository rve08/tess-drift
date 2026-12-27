# masses, light and tilt from: Gaia DR4 orbit (published) + delay of the eclipses + inner speeds. No mass is assumed for the third star. Monte Carlo over all quoted errors.
import numpy as np; from orb3d import G; c=299792.458; AU=149597870.7; rng=np.random.default_rng(5); n=200000; N=rng.normal
def pc(x,f='%.3g'): a=np.nanpercentile(x,[50,16,84]); return (f+' ('+f+' to '+f+')')%tuple(a)
def tilt(i1,i2): lo=np.minimum(abs(i1-i2),abs(180-i1-i2)); return lo,180-np.minimum(abs(i1+i2-180),abs(i1-i2))*1.
def get(t):
    g=G['T'+t]; P,e,i,a0,px=[g[k]+g[k+1]*N(size=n) for k in (0,2,8,10,12)]; return P,e,np.radians(i),a0/px
print('--- 264508409: bright star = third star (giant). delay size 237 +- 8 s')
P,e,i,aC=get('264508409'); A=237+8*N(size=n); aAB=A*c/AU/np.sin(i); f=0; ar=aAB+aC; Mt=ar**3/(P/365.25)**2; print('third star',pc(Mt*aAB/ar),'pair',pc(Mt*aC/ar),'total',pc(Mt),'mass ratio pair/third',pc(aC/aAB),'expected speed of the giant from positions',pc(2*np.pi*aC*AU*np.sin(i)/(P*86400*np.sqrt(1-e*e))))
K=7.84+.12*N(size=n); aC2=K*P*86400*np.sqrt(1-e*e)/(2*np.pi*np.sin(i))/AU; ar=aAB+aC2; Mt=ar**3/(P/365.25)**2; print('  same with my speed of the giant 7.84: third',pc(Mt*aAB/ar),'pair',pc(Mt*aC2/ar)); i1=85.6+1.5*N(size=n); lo=np.minimum(abs(np.degrees(i)-i1),abs(np.degrees(i)-180+i1)); hi=np.maximum(180-abs(180-np.degrees(i)-i1),180-abs(i1-np.degrees(i))); print('  tilt between orbits at least',pc(lo),'and at most',pc(np.minimum(np.degrees(i)+i1,360-np.degrees(i)-i1)))
print('--- 142148228: bright star = third star. delay 788 +- 27 s')
P,e,i,a0=get('142148228'); A=788+27*N(size=n); aAB=A*c/AU/np.sin(i); K=13.9+.8*N(size=n); aC=K*P*86400*np.sqrt(1-e*e)/(2*np.pi*np.sin(i))/AU; ar=aAB+aC; Mt=ar**3/(P/365.25)**2; print('my speed: third',pc(Mt*aAB/ar),'pair',pc(Mt*aC/ar),'light of pair',pc((aC-a0)/ar))
K=15.02+.2*N(size=n); aC=K*P*86400*np.sqrt(1-e*e)/(2*np.pi*np.sin(i))/AU; ar=aAB+aC; Mt=ar**3/(P/365.25)**2; print('Gaia speed: third',pc(Mt*aAB/ar),'pair',pc(Mt*aC/ar),'light of pair',pc((aC-a0)/ar))
def pairled(t,A,sA,Mab,sM,i1,s1):
    P,e,i,a0=get(t); aAB=(A+sA*N(size=n))*c/AU/np.sin(i); M=Mab+sM*N(size=n); y=P/365.25; MC=np.full(n,.5)
    for _ in range(60): ar=((M+MC)*y*y)**(1/3); MC=aAB/ar*(M+MC)
    ar=((M+MC)*y*y)**(1/3); l=(aAB-a0)/ar; Kab=2*np.pi*aAB*AU*np.sin(i)/(P*86400*np.sqrt(1-e*e)); I=np.degrees(i); j=i1+s1*N(size=n); print('---',t,'third star',pc(MC),'its share of the light',pc(l),'its speed',pc(Kab*M/MC),'outer tilt to the sky',pc(I),'| tilt between orbits at least',pc(np.minimum(abs(I-j),abs(I-180+j))))
pairled('164557531',357.7,1.5,2.47,.05,88.21,.24); pairled('164557531',357.7,1.5,2.75,.10,88.21,.24)
pairled('427240420',95.2,3.3,.55,.08,88.,2.); pairled('164784457',87,1.5,2.20,.05,76.03,.31)
