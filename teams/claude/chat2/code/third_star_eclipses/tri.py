"""light of three stars on two Kepler orbits (pair round, outer orbit free): discs with limb darkening in rings"""
import numpy as np
from clock import kep
G4=2.9591220828559115e-4      # AU^3 / (Msun d^2)
RS=0.00465047; CL=173.1446    # AU ; AU per day
NR=14; RI=np.sqrt((np.arange(NR)+.5)/NR); MU=np.sqrt(1-RI**2)
def overlap(d,r,R):
    """area of a disc of radius r (array rings) covered by a disc of radius R at distance d, as share of the r disc"""
    d=np.maximum(d,1e-12);a=np.clip((d*d+r*r-R*R)/(2*d*r),-1,1);b=np.clip((d*d+R*R-r*r)/(2*d*R),-1,1);k=np.maximum((-d+r+R)*(d+r-R)*(d-r+R)*(d+r+R),0);A=r*r*np.arccos(a)+R*R*np.arccos(b)-.5*np.sqrt(k)
    A=np.where(d>=r+R,0,np.where(d<=abs(R-r),np.pi*np.minimum(r,R)**2,A));return A/(np.pi*r*r)
def blocked(d,r,R,u):
    """share of the limb-darkened light of star r hidden by star R"""
    e=np.linspace(0,1,NR+1)**.5*r;near=d<r+R;o=np.zeros(len(d))
    if not near.any(): return o
    dd=d[near];C=np.array([np.zeros(len(dd))]+[overlap(dd,x,R)*x*x for x in e[1:]]);ring=np.diff(C,axis=0)/(r*r/NR);w=1-u*(1-MU);o[near]=(w[:,None]*ring).sum(0)/w.sum();return o
def pos(t,P,e,w,Tp,a,inc,Om=0.):
    M=2*np.pi*(((t-Tp)/P)%1);E=M+e*np.sin(M)
    for _ in range(12): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));r=a*(1-e*np.cos(E));x=r*np.cos(v+w);y=r*np.sin(v+w)*np.cos(inc);z=r*np.sin(v+w)*np.sin(inc)
    return x*np.cos(Om)-y*np.sin(Om),x*np.sin(Om)+y*np.cos(Om),z     # z towards us
def light(t,p):
    """p: dict mA mB mC RA RB RC (Suns), lA lB lC light shares (norm. inside), u, P1,T1 (B in front of A), i1, P2,e2,w2,Tp2,i2,dO. w2 belongs to the PAIR's centre, z towards us"""
    MP=p['mA']+p['mB'];MT=MP+p['mC'];a1=(G4*MP*(p['P1']/2/np.pi)**2)**(1/3);a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3)
    X,Y,Z=pos(t,p['P2'],p['e2'],p['w2'],p['Tp2'],a2*p['mC']/MT,p['i2'],p['dO']);tr=t+Z/CL   # light of the pair leaves later/earlier
    X,Y,Z=pos(tr,p['P2'],p['e2'],p['w2'],p['Tp2'],a2*p['mC']/MT,p['i2'],p['dO'])
    xb,yb,zb=pos(tr,p['P1'],0.,0.,p['T1']-p['P1']/4,a1,p['i1'])  # B relative to A, in front (z max) at T1
    f=p['mB']/MP;A=(X-f*xb,Y-f*yb,Z-f*zb);B=(X+(1-f)*xb,Y+(1-f)*yb,Z+(1-f)*zb);q=-MP/p['mC'];C=(X*q,Y*q,Z*q)
    S=[(A,p['RA']*RS,p['lA']),(B,p['RB']*RS,p['lB']),(C,p['RC']*RS,p['lC'])];F=np.zeros(len(t));L=p['lA']+p['lB']+p['lC']+p.get('l4',0)
    for i in range(3):
        h=np.zeros(len(t))
        for j in range(3):
            if i==j: continue
            d=np.hypot(S[i][0][0]-S[j][0][0],S[i][0][1]-S[j][0][1]);k=(S[j][0][2]>S[i][0][2])&(d<S[i][1]+S[j][1])
            if k.any(): h[k]+=blocked(d[k],S[i][1],S[j][1],p['u'])
        F+=S[i][2]*(1-np.minimum(h,1))
    return (F+p.get('l4',0))/L
if __name__=='__main__':
    p=dict(mA=1.4,mB=1.3,mC=.95,RA=1.8,RB=1.6,RC=.95,lA=.5,lB=.43,lC=.07,u=.4,P1=2.77532,T1=0.,i1=np.radians(88),P2=133.6,e2=.02,w2=0.,Tp2=30.,i2=np.radians(89.8),dO=0.)
    t=np.arange(-40,95,.005);y=light(t,p);import time;a=time.time();light(t,p);print('time',time.time()-a,'min',y.min());k=np.where(y<.99)[0];print(len(k))
