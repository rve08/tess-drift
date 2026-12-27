"""TIC 170740143: same three-star model; one line of stars in Gaia's speeds, clock of the pair from TESS, weight of star A from its light"""
import sys,csv,json,pickle,numpy as np
from tri import *
from dip import raw,D
import glob
from scipy.optimize import least_squares
TI='170740143';U=json.load(open(D+'plan.json'));u=[x for k in 'FNE' for x in U[k] if x['tic']==TI][0];RA,DE=u['ra'],u['dec'];S={}
for f in sorted(glob.glob(D+f'lc/{TI}/s*.fits')):
    x=raw(f,RA,DE);S[x[0]]=x
P1=2.1513777;CK=pickle.load(open(D+'clocks.pkl','rb'))[TI]
# T1: middle of a deep eclipse in S55
s,t,y,te,c=S[55];ph=(t/P1)%1;b=np.linspace(0,1,201);m=np.array([np.median(y[(ph>=a)&(ph<q)]) for a,q in zip(b,b[1:])]);T1=(np.argmin(m)+.5)/200*P1;T1+=np.round((2812-T1)/P1)*P1
W=[]
for s,(sn,t,y,te,c) in S.items():
    ev=1711.9;k0=[a for a in T1+np.arange(int((t[0]-T1)/P1*2)-1,int((t[-1]-T1)/P1*2)+2)*P1/2 if (abs(t-a)<.22).sum()*te>.4 and abs(a-ev)>.5]
    pr=[a for a in k0 if abs((a-T1)/P1-round((a-T1)/P1))<.1];se=[a for a in k0 if a not in pr]
    for a in (pr[:2]+pr[-2:]) : k=abs(t-a)<.22;W.append([s,t[k],y[k],1])
    for a in se[:1]+se[-1:]: k=abs(t-a)<.22;W.append([s,t[k],y[k],1])
    if s==15: k=(t>1711.35)&(t<1712.6);W.append([s,t[k],y[k],2])
R=[r for r in csv.DictReader(open(D+f'rvs/{TI}_EPOCH_PARAMETERS_RVS_SINGLE.csv')) if r['rv_validity_flag']=='true' and r['radial_velocity']];RV=np.array([(float(r['obs_time_rv'])-1802.5,float(r['radial_velocity']),float(r['radial_velocity_error'])) for r in R])
dl=sorted(S);NM=['mA','mB','mC','RA','RB','RC','lB','lC','u','P1','T1','i1','P2','ec','es','Tc','i2','dO']+[f'd{s}' for s in dl if s!=55]+['g','rj']
X0=dict(mA=1.1,mB=.7,mC=.5,RA=1.1,RB=.7,RC=.48,lB=.05,lC=.01,u=.45,P1=P1,T1=T1,i1=88.,P2=676.4,ec=-.37,es=.08,Tc=1711.9,i2=89.8,dO=0.,g=0.,rj=6.);LO=dict(mA=.6,mB=.1,mC=.05,RA=.5,RB=.2,RC=.05,lB=0.,lC=0.,u=.1,P1=P1-2e-4,T1=T1-.05,i1=80,P2=670,ec=-.6,es=-.6,Tc=1709.5,i2=88,dO=-30,g=-150,rj=.1);HI=dict(mA=1.8,mB=1.6,mC=1.8,RA=2.5,RB=2.5,RC=2.,lB=.6,lC=.4,u=.8,P1=P1+2e-4,T1=T1+.05,i1=90,P2=682,ec=.6,es=.6,Tc=1714.5,i2=92,dO=30,g=150,rj=30)
for s in dl: X0[f'd{s}']=0.;LO[f'd{s}']=-.6;HI[f'd{s}']=2.5
SGN=1
def pars(v):
    q=dict(zip(NM,v));e=min(np.hypot(q['ec'],q['es']),.9);w3=np.arctan2(q['es'],q['ec']);f=(3*np.pi/2 if SGN>0 else np.pi/2)-w3;E=2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2));Tp=q['Tc']-q['P2']/2/np.pi*(E-e*np.sin(E))
    return dict(mA=q['mA'],mB=q['mB'],mC=q['mC'],RA=q['RA'],RB=q['RB'],RC=q['RC'],lA=1.,lB=q['lB'],lC=q['lC'],u=q['u'],P1=q['P1'],T1=q['T1'],i1=np.radians(q['i1']),P2=q['P2'],e2=e,w2=w3,Tp2=Tp,i2=np.radians(q['i2']),dO=np.radians(q['dO'])),q
def speedA(t,p):
    h=.002;MP=p['mA']+p['mB'];MT=MP+p['mC'];a1=(G4*MP*(p['P1']/2/np.pi)**2)**(1/3);a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3)
    def z(t): Z=pos(t,p['P2'],p['e2'],p['w2'],p['Tp2'],a2*p['mC']/MT,p['i2'],0)[2];return Z-p['mB']/MP*pos(t+Z/CL,p['P1'],0.,0.,p['T1']-p['P1']/4,a1,p['i1'])[2]
    return -(z(t+h)-z(t-h))/(2*h)*1731.4568
def resid(v,full=False):
    p,q=pars(v);o=[];keep=[];l0=1+p['lB']+p['lC'];MP=p['mA']+p['mB'];MT=MP+p['mC'];a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3)
    for s,t,y,k in W:
        pp=dict(p);pp['l4']=l0*q.get(f'd{s}',0.);h=S[s][3];m=(light(t-h/3,pp)+light(t,pp)+light(t+h/3,pp))/3;x=(t-t.mean())/np.ptp(t);M=np.column_stack([m,m*x]);c=np.linalg.lstsq(M,y,rcond=None)[0];r=(y-M@c)/.004*(1.5 if k==2 else 1);o.append(r);keep.append((s,t,y/(M@c/m),m,k))
    # Gaia: path of the light centre 0.434 AU, e 0.367, tilt 88.84, direction
    j=q['rj'];er=np.hypot(RV[:,2],j);va=speedA(RV[:,0],p);rv=(RV[:,1]-va-q['g'])/er;fc=p['lC']/l0;ph=a2*abs(p['mC']/MT-fc)
    pr=[(q['P2']-675.67)/1.28,(p['e2']-.367)/.021,(q['i2']-88.84)/.6,(ph-.4344)/.02,(q['mA']-1.1)/.08,(q['RA']-1.15)/.1,(q['u']-.45)/.1,q['dO']/10]
    # Gaia's line-up date of the same kind: 1716.2 +- 4.9 (direction and nearest point go together)
    pr.append((q['Tc']-1716.2)/4.9)
    if full: return keep,(va,q['g']),ph,a2,fc
    return np.concatenate(o+[np.clip(rv,-6,6),np.sqrt(2*np.log(er/RV[:,2]*3)),pr])
SC=dict(mA=.05,mB=.05,mC=.05,RA=.03,RB=.03,RC=.03,lB=.02,lC=.01,u=.1,P1=1e-6,T1=1e-3,i1=.5,P2=.5,ec=.02,es=.02,Tc=.1,i2=.1,dO=5,g=5,rj=2)
def fit(x0,**k):
    lo=np.array([LO[n] for n in NM]);hi=np.array([HI[n] for n in NM]);x=np.clip(np.array([x0[n] for n in NM]),lo+1e-9,hi-1e-9);return least_squares(resid,x,bounds=(lo,hi),x_scale=np.array([SC.get(n,.03) for n in NM]),loss='soft_l1',f_scale=3.,**k)
def job(a):
    global SGN
    SGN=a.pop('SGN');x=dict(X0,**a)
    try: f=fit(x,max_nfev=50);return SGN,f.cost,f.x
    except Exception as e: return SGN,1e9,repr(e)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    import time
    print('T1',T1,'windows',len(W),sum(len(w[1]) for w in W),'speeds',len(RV));rng=np.random.default_rng(3);A=[]
    for sg in(1,-1):
        for i in range(8):
            w=1 if i%2 else -1;A.append(dict(SGN=sg,ec=-.36*w,es=.08*w,Tc=rng.uniform(1711,1712.6),i2=rng.uniform(89.3,90.4),RC=rng.uniform(.3,.7),mC=rng.uniform(.35,.7),mB=rng.uniform(.5,.85),i1=rng.uniform(86,89.5)))
    R=[];t=time.time()
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(job,A): R.append(r);print(r[0],round(r[1],1),' '.join(f'{n}={v:.4g}' for n,v in zip(NM,r[2])) if r[1]<1e8 else r[2],round(time.time()-t),flush=True);pickle.dump(R,open('m170.pkl','wb'))
    print('END')
