# V548 Cyg: own clocks for eclipses and pulses, from raw light
import numpy as np,glob,sys,json
from astropy.io import fits
from scipy.optimize import least_squares
P0=1.8052185;FO=1/P0
def load(col='SAP_FLUX',tag='SPOC'):
    out=[]
    for f in sorted(glob.glob(f'/home/claude/rv/et/lc/165310952/s*_{tag}.fits')):
        h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d[col],float);q=d['QUALITY'];k=np.isfinite(t)&np.isfinite(y)&(q==0);t,y=t[k],y[k];out.append((int(f.split('/s')[-1][:4]),t,y/np.percentile(y,90)))
    return out
def segs(t,gap=.5,extra=6.):   # pieces for the slow trend: new piece after a gap
    b=np.r_[0,np.where(np.diff(t)>gap)[0]+1,len(t)];return [(b[i],b[i+1]) for i in range(len(b)-1)]
def trend(t):
    cols=[]
    for a,b in segs(t):
        n=b-a
        if n<30: 
            c=np.zeros(len(t));c[a:b]=1;cols.append(c);continue
        x=(t[a:b]-t[a:b].mean())/(np.ptp(t[a:b])/2+1e-9);deg=max(1,min(5,int(np.ptp(t[a:b])/2.5)))
        for k in range(deg+1): c=np.zeros(len(t));c[a:b]=np.polynomial.legendre.legval(x,[0]*k+[1]);cols.append(c)
    return np.array(cols).T
def binb(t,P=P0,T0=0.,H=70):
    w=2*np.pi*(t-T0)/P;return np.column_stack([f(k*w) for k in range(1,H+1) for f in(np.cos,np.sin)])
def pulse(t,F):return np.column_stack([f(2*np.pi*fk*(t-2800.)) for fk in F for f in(np.cos,np.sin)]) if len(F) else np.zeros((len(t),0))
def solve(t,y,F,H=70,clip=5):
    k=np.ones(len(t),bool);Tr,Bi,Pu=trend(t),binb(t,H=H),pulse(t,F);X=np.c_[Tr,Bi,Pu]
    for _ in range(3):
        q=np.linalg.lstsq(X[k],y[k],rcond=None)[0];r=y-X@q;s=1.48*np.median(abs(r[k]));k=abs(r)<clip*s
    nt,nb=Tr.shape[1],Bi.shape[1];return dict(q=q,r=r,k=k,s=s,tr=Tr@q[:nt],bi=Bi@q[nt:nt+nb],pu=Pu@q[nt+nb:],qb=q[nt:nt+nb],qp=q[nt+nb:],X=X)
def amp(t,r,fr):
    # least-squares spectrum with evenly spaced frequencies (direct sums)
    df=fr[1]-fr[0];z=np.exp(-2j*np.pi*fr[0]*t)*r;st=np.exp(-2j*np.pi*df*t);o=np.empty(len(fr),complex)
    for i in range(len(fr)): o[i]=z.sum();z=z*st
    return 2*abs(o)/len(t)
if __name__=='__main__':
    L=load();G=[[14,16],[54,55,56],[74,75,76],[81,82,83]];Y={s:(t,y) for s,t,y in L};F=[];hist=[]
    # find frequencies: prewhiten sector by sector binary, joint spectrum = mean of the group power
    fr=np.arange(3.,45.,.002)
    for it in range(30):
        pw=np.zeros(len(fr))
        for g in G[1:]:
            t=np.concatenate([Y[s][0] for s in g]);r=[]
            for s in g:
                o=solve(*Y[s],F);x=o['r'].copy();x[~o['k']]=0;r.append(x)
            pw+=amp(t,np.concatenate(r),fr)**2
        pw=np.sqrt(pw/3);i=pw.argmax();noise=np.median(pw[(abs(fr-fr[i])<2)])
        # refine frequency
        f=fr[i];hist.append((f,pw[i],pw[i]/noise));print('%2d f %.4f amp %.1f ppm S/N %.1f'%(it+1,f,pw[i]*1e6,pw[i]/noise),flush=True)
        if pw[i]/noise<5: break
        F.append(f)
        # polish all frequencies on each long run by phases in the three sectors
        for j in range(len(F)):
            sl=[]
            for g in G[1:]:
                a=[]
                for s in g:
                    o=solve(*Y[s],F) if j==0 else C[s];
                    if j==0: 
                        if s==G[1][0]: C={}
                        C[s]=o
                    a.append((np.mean(Y[s][0]),np.arctan2(-o['qp'][2*j+1],o['qp'][2*j])))
            for g in G[1:]:
                a=np.array([(np.mean(Y[s][0]),np.arctan2(-C[s]['qp'][2*j+1],C[s]['qp'][2*j])) for s in g]);a[:,1]=np.unwrap(a[:,1]);sl.append(np.polyfit(a[:,0],a[:,1],1)[0]/2/np.pi)
            d=np.median(sl)
            if abs(d)<.004: F[j]+=d
    json.dump(dict(F=F,hist=hist),open('v548_freq.json','w'));print(np.round(F,5))
