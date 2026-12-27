# Summary of the chains, and the outer orbit they predict for Gaia (third star relative to the pair: P, e, w, closest approach, tilt to the sky, size)
import sys,json,pickle,glob;sys.path.insert(0,'code')
import numpy as np
from tb_list import imut
G=2.9591220828559110e-4;C=173.14463267424
def load(f,burn=.35,n=400,seed=0):
    d=pickle.load(open(f,'rb'));o=d['chain'];o=o[int(len(o)*burn):];P=np.concatenate([x[0] for x in o]);L=np.concatenate([x[1] for x in o]);I=np.concatenate([x[2] for x in o]);B=[b for x in o for b in x[3]];rng=np.random.default_rng(seed);k=rng.choice(len(P),n,replace=False);return d,P[k],L[k],I[k],[B[i] for i in k],len(P)
def derive(P,I,i0,t0=2600.):
    m1,m2,m3,h,di,lP,ho,ko,lo,io,dO=P.T;Po=np.exp(lP);e=np.hypot(ho,ko);w=np.arctan2(ho,ko);M=(lo-w)%(2*np.pi);Tp=t0-M/2/np.pi*Po;Tp=Tp+np.round((1300-Tp)/Po)*Po;Mt=m1+m2+m3;a=(G*Mt*(Po/2/np.pi)**2)**(1/3)*.0
    a=(G*Mt)**(1/3)*(Po/2/np.pi)**(2/3);f=m3/Mt;ei=np.hypot(h,I[:,1]);K=2*np.pi*a*f*np.sin(np.radians(io))/Po/np.sqrt(1-e*e)*1731.45683
    return dict(P=Po,e=e,w_deg=np.degrees(w)%360,Tp=Tp,i_deg=io,m1=m1,m2=m2,m3=m3,a_au=a,f3=f,pair_orbit_au=a*f,K_pair_kms=K,mutual=imut(i0+di,io,dO),dOm=(dO+180)%360-180,e_in=ei,ltt_s=a*f*np.sin(np.radians(io))/C*86400)
if __name__=='__main__':
    for f in sys.argv[1:]:
        d,P,L,I,B,N=load(f,n=2000);x=derive(P,I,d['i0']);print(f,N,'draws','lnp med %.1f'%np.median(L),'tilt misfit',np.round(np.percentile([b[0] for b in B],[16,50,84]),1),'scale',np.round(np.percentile([b[1] for b in B],[16,50,84]),2),'predicted tilt change',np.round(np.percentile([b[2] for b in B],[16,50,84]),3))
        for k,v in x.items():print('  %-14s'%k,np.array2string(np.percentile(v,[2.5,16,50,84,97.5]),precision=3,suppress_small=True))
