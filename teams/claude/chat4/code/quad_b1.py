from two import *
from a1 import run
P1,T1=np.load('p1_298264838.npy'); Pc=.2912787; D=load('298264838'); D={s:v for s,v in D.items()}
# pair c (contact): remove by folding both at once, 10 rounds
def both(D,Pc,nb1=200,nbc=60,it=10):
    o={}
    for s,(t,y) in D.items():
        a=((t-T1)/P1)%1; c=((t-T1)/Pc)%1; tr=trend(t,y,6.); y=y/tr; m1=np.ones(nb1);mc=np.ones(nbc)
        for _ in range(it): m1=binmed(a,y/curve(c,mc),nb1); m1/=np.median(m1); mc=binmed(c,y/curve(a,m1),nbc); mc/=mc.mean()
        o[s]=(t,y,a,c,m1,mc)
    return o
# refine Pc on all data
t=np.concatenate([v[0] for v in D.values()]); B=both(D,Pc); r=np.concatenate([B[s][1]/curve(B[s][2],B[s][4]) for s in B])-1; tt=np.concatenate([B[s][0] for s in B]); k=np.abs(r)<.06
ps=lambda P:np.abs(np.sum(r[k]*np.exp(4j*np.pi*tt[k]/P)))**2
g=Pc*(1+np.linspace(-3e-5,3e-5,3001)); z=[ps(p) for p in g]; Pc=g[int(np.argmax(z))]; print('contact period %.7f'%Pc); B=both(D,Pc)
for s in B: t_,y,a,c,m1,mc=B[s]; q=np.sort(mc); print('S%d pair depth %.4f  contact peak-to-peak %.4f, two minima %.4f %.4f'%(s,1-m1.min(),mc.max()-mc.min(),*[1-x for x in (np.min(np.r_[mc[np.argmin(mc)]]),np.min(np.roll(mc,30-np.argmin(mc))[np.r_[0:12,48:60]]))]))
# phase of contact pair per sector (own clock) and O-C
print('contact clock per sector (s):',end=' '); O=[]
for s in B:
    t_,y,a,c,m1,mc=B[s]; w=y/curve(a,m1)-1; ph=np.angle(np.sum(w*np.exp(-4j*np.pi*(t_-2700)/Pc)))/(4*np.pi)*Pc*86400; O.append((s,np.mean(t_),ph)); print('S%d %.0f'%(s,ph),end=' ')
print()
# dilution: amplitude of the contact wave while pair 1 is in eclipse
A=[];
for lo,hi,n in ((-.012,.012,'inside main eclipse'),(.08,.42,'outside'),(.488,.512,'opposite')):
    S=0;N=0
    for s in B:
        t_,y,a,c,m1,mc=B[s]; x=(a+.5)%1-.5 if lo<0 else a; q=(x>lo)&(x<hi); w=(y/curve(a,m1)-1)[q]; M=(curve(c,mc)-1)[q]; S+=(w*M).sum(); N+=(M*M).sum()
    print(n,'contact amplitude relative to average %.3f +- %.3f'%(S/N,.0058/np.sqrt(N)))
al=np.concatenate([B[s][1]/curve(B[s][3],B[s][5]) for s in B]); a=np.concatenate([B[s][2] for s in B]); m=binmed(a,al,400); np.save('b_pair.npy',m); mc=np.mean([B[s][5] for s in B],0); np.save('b_contact.npy',mc); i=int(np.argmin(m)); m2=np.roll(m,200-i); print('pair depth %.4f, deepest elsewhere %.4f at phase %.3f'%(1-m2[200]/np.median(m),1-np.r_[m2[:185],m2[215:]].min()/np.median(m),(np.argmin(np.r_[m2[:185],np.full(30,9),m2[215:]])-200)/400))
np.save('b_par.npy',[P1,T1,Pc])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt; f,x=plt.subplots(2,1,figsize=(11,9)); x[0].plot(np.arange(400)/400-.5,m2); x[1].plot(np.arange(120)/60,np.r_[mc,mc],'.-'); plt.savefig('b.png',dpi=55)
