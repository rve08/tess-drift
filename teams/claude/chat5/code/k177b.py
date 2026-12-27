import sys;sys.path.insert(0,'code')
from k177 import *
import csv
o=np.load('out/k177_pdc.npy');s,t=o[:,0],o[:,1];amp=o[:,2:8];ph=o[:,8:14];e=o[:,14:26];epoch=2600
def line(t,p,per,k,name,ea):
    # p: phase in turns of harmonic k; time of signal = -p/k*per + n*per/k ... unwrap around the first guess, fit a line
    d=p.copy();d=(d-d[0]+.5)%1-.5+d[0];err=ea/2/np.pi;A=np.c_[np.ones_like(t),(t-t.mean())/1000];w=1/np.hypot(err,.0)
    for _ in range(5):q=np.linalg.lstsq(A*w[:,None],d*w,rcond=None)[0];r=d-A@q;j=np.sqrt(max(0,r.var(ddof=2)-np.mean(err**2)));w=1/np.hypot(err,j)
    C=np.linalg.inv((A*w[:,None]).T@(A*w[:,None]));dP=per**2/k*q[1]/1000;eP=per**2/k*np.sqrt(C[1,1])/1000;print(name,'scatter around a line %.4f turn (%.0f s), error per sector %.4f; period %.7f +- %.7f d'%(r.std(ddof=2)/k,r.std(ddof=2)/k*per*86400,err.mean()/k,per+dP,eP));return r/k*per*86400,per+dP
r2,Pn=line(t,ph[:,1],P2,2,'0.6456 d, second harmonic:',e[:,2]/amp[:,1]);r1,_=line(t,ph[:,0],P2,1,'0.6456 d, first harmonic:',e[:,0]/amp[:,0])
print('late by (s), harmonic 2:',dict(zip(s.astype(int),np.round(r2).astype(int))))
rp,Pp=line(t,o[:,28],P1,2,'0.4113 d pair:',np.full(len(t),2e-4));print('late by (s), 0.4113 d pair:',dict(zip(s.astype(int),np.round(rp).astype(int))))
print('second harmonic amplitude: mean %.3f%% spread %.1f%%; per season'%(100*amp[:,1].mean(),100*amp[:,1].std()/amp[:,1].mean()),[round(100*amp[(t>a)&(t<b),1].mean(),3) for a,b in((1500,1700),(2900,3250),(3600,3800),(3800,4000))]);print('first harmonic (part in phase with its mean) per season',[round(100*(amp[:,0]*np.cos(2*np.pi*(ph[:,0]-ph[:,0].mean())))[(t>a)&(t<b)].mean(),3) for a,b in((1500,1700),(2900,3250),(3600,3800),(3800,4000))])
# odd minus even dip, from harmonics 1,3 at the two dip times
D=[]
for i in range(len(t)):
    c=amp[i]*np.exp(2j*np.pi*ph[i]);x=np.linspace(0,1,2000);y=sum((c[k]*np.exp(2j*np.pi*(k+1)*x)).real for k in range(6));j=np.argmin(y);half=(np.arange(2000)+1000)%2000;m2=min(range(2000),key=lambda q:y[q] if abs((x[q]-x[j]+.5)%1-.5)>.25 else 9);D.append((100*(y[m2]-y[j]),x[j],x[m2]))
D=np.array(D);print('second dip shallower than the first by (%):',np.round(D[:,0],2),'phase of deepest dip',np.round(D[:,1],2))
# periodogram of the leftovers around 1.549 per day, all data; is there a rotation-like spread?
R=load();T=[];Y=[]
for ss,tt,yy,cr in R:
    q,m,t3,y3,A,r,k,sg,C=fit(tt,yy,P1,P2);z=r+A[:,m+20:m+32]@q[m+20:m+32];b=np.floor(t3*96).astype(int);u,inv=np.unique(b,return_inverse=True);n=np.bincount(inv,k);g=n>4;T.append((np.bincount(inv,t3*k)/np.maximum(n,1))[g]);Y.append((np.bincount(inv,z*k)/np.maximum(n,1))[g])
T,Y=np.concatenate(T),np.concatenate(Y);np.savez('out/k177_left.npz',T=T,Y=Y);span=np.ptp(T);f=np.arange(.2,12,.1/span*3)
def pw(T,Y,f):
    out=np.zeros(len(f))
    for a in range(0,len(f),400):
        x=2*np.pi*np.outer(f[a:a+400],T);c,s_=np.cos(x),np.sin(x);out[a:a+400]=2/len(T)*np.hypot(c@Y,s_@Y)
    return out
f=np.arange(.2,12,.25/27);S=np.zeros(len(f))
for ss in range(len(R)):
    tt,yy,_=None,None,None
A=np.mean([pw(T[(T>a-15)&(T<a+15)],Y[(T>a-15)&(T<a+15)]-Y[(T>a-15)&(T<a+15)].mean(),f) for a in t],0);o_=np.argsort(-A);pk=[]
for i in o_:
    if all(abs(f[i]-x[0])>.12 for x in pk):pk.append((f[i],A[i]))
    if len(pk)>=10:break
print('strongest leftovers (per day, %, period d):',[(round(a,3),round(100*b,3),round(1/a,4)) for a,b in pk]);np.save('out/k177_pg.npy',np.c_[f,A])
