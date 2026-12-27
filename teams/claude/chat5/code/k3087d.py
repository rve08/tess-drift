# step 5: slow gravity (tipping averaged over the outer orbit) for two pairs on Gaia's orbit. Which tilts switch both eclipses off between 2021 and 2023, and when are they back?
import numpy as np
rng=np.random.default_rng(3);N=4000000;P2,e=262.09,.129;io=np.radians(84.68+.82*rng.normal(size=N));sgn=rng.choice([-1,1],N)
def pair(P,mp,mo,Rs,cim,h0,sg):
    # angle of this pair's plane against our line of sight: s(t)=cos i; node period from Borkovits et al. 2015
    im=np.arccos(cim);Pn=4/3*P2**2/P*(mp+mo)/mo*(1-e*e)**1.5/np.maximum(abs(cim),1e-3);a=(mp*(P/365.25)**2)**(1/3)*215.03;lim=Rs/a
    return (lambda t:np.cos(im)*np.cos(io)+np.sin(im)*np.sin(io)*np.cos(h0+sg*2*np.pi*(t-2000)/Pn)),lim,Pn
def draw(n):return rng.uniform(.8,2.,n)+rng.uniform(.8,2.,n)
mA,mB=draw(N),draw(N);RA,RB=(.95*m*rng.uniform(.95,1.4,N) for m in(mA,mB))      # sum of the two radii in Suns
cA,cB=rng.uniform(-1,1,N),rng.uniform(-1,1,N);hA,hB=rng.uniform(0,2*np.pi,(2,N));out={}
for n,P,mp,mo,R,c,h in(('A',8.2186,mA,mB,RA,cA,hA),('B',11.167,mB,mA,RB,cB,hB)):
    s,lim,Pn=pair(P,mp,mo,R,c,h,-np.sign(c));b=lambda t:abs(s(t))/lim
    # impact 1 = edges just touch. early eclipses seen, late ones not
    early=(b(1610)<.97)&(b(2348)<.97);
    if n=='B':early&=(b(1667)<.8)&(b(1840)<.8)&(b(2348)>b(1610))     # deep in 2019, 3 times shallower in 2021
    else:early&=(b(1610)>.6)&(b(2348)>.6)                             # shallow both times
    late=np.all([b(t)>1 for t in(3069,3096,4128,4177)],0);k=early&late;out[n]=(k,s,lim,Pn);print('pair',n,'seen in 2019 and 2021: %.2f%% of random tilts; of those gone in 2023 and 2026: %.0f%%'%(100*early.mean(),100*(early&late).sum()/early.sum()))
    im=np.degrees(np.arccos(abs(c[k])));print('    angle to the outer orbit 68%%: %.0f to %.0f deg; full turn of the plane %.0f to %.0f years'%(*np.percentile(im,[16,84]),*np.percentile(Pn[k]/365.25,[16,84])))
    t=np.arange(4177,4177+200*365.25,60.);ix=np.where(k)[0][:3000];ret=[]
    for q in ix:
        si=np.arccos(c[q]);v=abs(np.cos(si)*np.cos(io[q])+np.sin(si)*np.sin(io[q])*np.cos(h[q]-np.sign(c[q])*2*np.pi*(t-2000)/Pn[q]))/lim[q];j=np.argmax(v<1);ret.append(t[j] if v[j]<1 else np.inf)
    ret=2014.94+np.array(ret)/365.25;print('    eclipses return (years):',np.percentile(ret,[5,16,50,84,95]).round(0))
