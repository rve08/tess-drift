"""DM Sge: one model of three stars for TESS light (pair eclipses, both kinds of third-star dips), Gaia's double speeds, with Gaia's lap and tilt as only outside help"""
import sys,csv,json,pickle,numpy as np
from tri import *
from dip import raw,D
import glob
from scipy.optimize import least_squares
TI='353151196';RA,DE=288.77454,18.431110;CKM=299792.458
S={};
for f in sorted(glob.glob(D+f'lc/{TI}/s*.fits')):
    x=raw(f,RA,DE)
    S[x[0]]=x
T1=2791.23;P1=2.775322
W=[]   # windows: sector, t, y, err
EV={40:(2390.6,2392.7),54:(2789.4,2791.75),81:(3524.95,3527.0)}
for s,(sn,t,y,te,c) in S.items():
    n0=int(np.ceil((t[0]-T1)/P1*2));n1=int((t[-1]-T1)/P1*2);k0=[]
    for n in range(n0,n1+1):
        a=T1+n*P1/2
        if s in EV and EV[s][0]-.3<a<EV[s][1]+.3: continue
        k0.append(a)
    cl=[a for a in k0 if ((abs(t-a)<.33).sum()*te>.6)];cl=(cl[:2]+cl[-2:]) if s==14 else cl[:2]+cl[-2:]
    for a in cl: k=abs(t-a)<.33;W.append([s,t[k],y[k],1])
    if s in EV:
        a,b=EV[s];k=(t>a)&(t<b);W.append([s,t[k],y[k],2])
for w in W:
    s,t,y,o=w;q=np.array([1.0]);e=.0022;w.append(e)
R=[r for r in csv.DictReader(open(D+f'rvs/{TI}_EPOCH_PARAMETERS_RVS_DOUBLE.csv'))];RV=np.array([(float(r['obs_time_rv'])-1802.5,float(r['radial_velocity_primary']),float(r['radial_velocity_primary_error']),float(r['radial_velocity_secondary']),float(r['radial_velocity_secondary_error'])) for r in R if r['radial_velocity_primary'] and r['radial_velocity_secondary'] and r['rv_validity_flag_primary']=='true' and r['rv_validity_flag_secondary']=='true'])
# Gaia's 'primary' is star B (in front at the deeper eclipse) in 8 of 10 visits; in two the labels are swapped (the pair's own clock says which is which)
sn=np.sin(2*np.pi*(RV[:,0]-T1)/P1);B1=(RV[:,1]-RV[:,3])*sn>0;RV=np.array([(r[0],r[3],r[4],r[1],r[2]) if b else (r[0],r[1],r[2],r[3],r[4]) for r,b in zip(RV,B1)])
NM=['mA','mB','mC','RA','RB','RC','lB','lC','u','P1','T1','i1','P2','ec','es','Tc','i2','dO','d14','d54','d80','d81','g','rj']
X0=dict(mA=1.8,mB=1.7,mC=1.1,RA=1.9,RB=1.7,RC=1.1,lB=.7,lC=.12,u=.4,P1=P1,T1=T1,i1=88.,P2=133.68,ec=0.,es=0.,Tc=2790.6,i2=90.2,dO=0.,d14=0.,d54=0.,d80=-.09,d81=-.08,g=0.,rj=3.)
LO=dict(d14=-.3,mA=.7,mB=.7,mC=.2,RA=.8,RB=.8,RC=.2,lB=.1,lC=.0,u=0.,P1=P1-.0005,T1=T1-.05,i1=80,P2=132.4,ec=-.3,es=-.3,Tc=2789.,i2=86,dO=-15,d54=-.3,d80=-.3,d81=-.3,g=-80,rj=.1)
HI=dict(d14=.3,mA=4,mB=4,mC=4,RA=4,RB=4,RC=4,lB=1.6,lC=.8,u=.9,P1=P1+.0005,T1=T1+.05,i1=90,P2=135.2,ec=.3,es=.3,Tc=2792.,i2=94,dO=15,d54=.3,d80=.3,d81=.3,g=80,rj=20)
SGN=1   # +1: third star in front at Tc (S54)
def pars(v):
    q=dict(zip(NM,v));e=np.hypot(q['ec'],q['es']);w3=np.arctan2(q['es'],q['ec']);  # w3: direction for the orbit of the pair's centre
    # at Tc the pair is farthest from us (third star in front): v+w=270 deg for the pair
    f=(3*np.pi/2 if SGN>0 else np.pi/2)-w3;E=2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2));Tp=q['Tc']-q['P2']/2/np.pi*(E-e*np.sin(E));lA=1.
    return dict(mA=q['mA'],mB=q['mB'],mC=q['mC'],RA=q['RA'],RB=q['RB'],RC=q['RC'],lA=lA,lB=q['lB'],lC=q['lC'],u=q['u'],P1=q['P1'],T1=q['T1'],i1=np.radians(q['i1']),P2=q['P2'],e2=e,w2=w3,Tp2=Tp,i2=np.radians(q['i2']),dO=np.radians(q['dO'])),q
def speeds(t,p):
    h=.002;o=[]
    MP=p['mA']+p['mB'];MT=MP+p['mC'];a1=(G4*MP*(p['P1']/2/np.pi)**2)**(1/3);a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3)
    def z(t):
        Z=pos(t,p['P2'],p['e2'],p['w2'],p['Tp2'],a2*p['mC']/MT,p['i2'],0)[2];zb=pos(t+Z/CL,p['P1'],0.,0.,p['T1']-p['P1']/4,a1,p['i1'])[2];f=p['mB']/MP;return Z-f*zb,Z+(1-f)*zb
    a,b=z(t+h),z(t-h);return [-(x-y)/(2*h)*1731.4568 for x,y in zip(a,b)]
def resid(v,full=False):
    p,q=pars(v);o=[];keep=[];l0=p['lA']+p['lB']+p['lC']
    for s,t,y,k,e in W:
        pp=dict(p);pp['l4']=l0*{14:q['d14'],54:q['d54'],80:q['d80'],81:q['d81']}.get(s,0.)
        h=S[s][3];m=(light(t-h/3,pp)+light(t,pp)+light(t+h/3,pp))/3;x=(t-t.mean())/np.ptp(t);M=np.column_stack([m,m*x]+([m*x*x] if k==2 else []));c=np.linalg.lstsq(M,y,rcond=None)[0];r=(y-M@c)/e*(1.6 if k==2 else 1);o.append(r);keep.append((s,t,y/(M@c/m),m,k))
    va,vb=speeds(RV[:,0],p);j=q['rj'];ra=(RV[:,1]-va-q['g'])/np.hypot(RV[:,2],j);rb=(RV[:,3]-vb-q['g'])/np.hypot(RV[:,4],j)
    n=np.sqrt(2*np.log(np.hypot(RV[:,2],j)/RV[:,2]*3)+2*np.log(np.hypot(RV[:,4],j)/RV[:,4]*3))
    pr=[(q['P2']-133.25)/.33,(q['i2']-90.7)/2.1,(q['u']-.4)/.1,q['dO']/5.]
    # colour/light: Gaia's parallax orbit of the light centre 0.1531 +- 0.006 AU
    MT=p['mA']+p['mB']+p['mC'];a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3);fc=p['lC']/l0;ph=abs(a2*(p['mC']/MT-fc));pr.append((ph-.1531)/.03)
    if full: return keep,(va,vb,q['g']),ph,a2,fc
    return np.concatenate(o+[ra,rb,n,pr])
def fit(x0,**k):
    lo=np.array([LO[n] for n in NM]);hi=np.array([HI[n] for n in NM]);x=np.clip(np.array([x0[n] for n in NM]),lo+1e-9,hi-1e-9);sc=np.array([.1,.1,.1,.05,.05,.05,.05,.02,.1,1e-5,1e-3,.5,.1,.02,.05,.1,.2,3,.02,.02,.02,.02,2,1]);return least_squares(resid,x,bounds=(lo,hi),x_scale=sc,loss='soft_l1',f_scale=3.,**k)
