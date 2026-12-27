# one star pair for all seasons; let ONLY the tilt change, or ONLY foreign light, or nothing, or only the radius ratio. Which explains the eclipse shapes?
import numpy as np,batman,sys; from phot import *; from scipy.optimize import least_squares
SE=[('2019-20',[('tp',17),('tp',18),('tp',24)]),('2022',[('tp',57),('tp',58)]),('early 2024',[('tp',77),('tp',78)]),('late 2024',[('ffi',84),('ffi',85)])]
R=float(sys.argv[1]) if len(sys.argv)>1 else 2.0; n=70; ed=np.linspace(-.17,.17,n+1); xc=(ed[1:]+ed[:-1])/2; D=[]; EX=[]
G=2.8
for nm,L in SE:
    X=[];Y=[]
    for kind,s in L:
        t,y,ex,*_=light(kind,s,R); E=eclipses(t,y,ex,T0,G); tc=E[:,1]/86400; 
        # clock of this season from a common straight line
        for k,o in zip(E[:,0],E[:,1]):
            x=t-T0-k*P; m=np.abs(x)<.18; X.append((x[m],y[m],k)); 
    D.append(X); EX.append(ex)
al=[(k,o) for X in D for (_,_,k),o in ((z,0) for z in X)]
E0=[]; 
for (nm,L) in SE:
    for kind,s in L: t,y,ex,*_=light(kind,s,R); E=eclipses(t,y,ex,T0,G); E0+=list(E[:,[0,1,4]])
E0=np.array(E0); A=np.vander(E0[:,0],2); w=1/np.hypot(E0[:,2],20); cl=np.linalg.lstsq(A*w[:,None],E0[:,1]*w,rcond=None)[0]; print('clock: period %.7f d, scatter around a straight line %.0f s'%(P+cl[0]/86400,np.std(E0[:,1]-A@cl)))
# bin: each eclipse divided by its own line through the light outside
B=[];S=[]
for X in D:
    a=[]
    for x,y,k in X:
        x=x-(cl[0]*k+cl[1])/86400; o=np.abs(x)>.075; c=np.polyfit(x[o],y[o],2); z=y/np.polyval(c,x); a.append([np.mean(z[(x>=l)&(x<h)]) if ((x>=l)&(x<h)).sum()>0 else np.nan for l,h in zip(ed[:-1],ed[1:])])
    a=np.array(a); B.append(np.nanmedian(a,0)); S.append(np.maximum(1.25*np.nanstd(a,0)/np.sqrt(np.isfinite(a).sum(0)),3e-5))
B=np.array(B);S=np.array(S); S=np.median(S,1)[:,None]*np.ones_like(S)
pm=batman.TransitParams(); pm.t0=0; pm.per=P; pm.ecc=0; pm.w=90; pm.limb_dark='quadratic'
M=None
def mod(k,ra,inc,u,l,ex):
    pm.rp=k; pm.a=ra; pm.inc=inc; pm.u=[u,.2]; m=batman.TransitModel(pm,xc,supersample_factor=5,exp_time=max(ex,ed[1]-ed[0]),max_err=.5); return 1+(m.light_curve(pm)-1)/(1+l)
ns=len(B)
def un(p,mode):
    k,a,u=p[0],p[1],p[2]; i=np.full(ns,p[3]); l=np.zeros(ns); kk=np.full(ns,k)
    if mode=='tilt': i=i+np.r_[0,p[4:4+ns-1]]
    if mode=='foreign light': l=np.r_[0,p[4:4+ns-1]]
    if mode=='both': i=i+np.r_[0,p[4:4+ns-1]]; l=np.r_[0,p[4+ns-1:4+2*ns-2]]
    return kk,a,u,i,l
def res(p,mode): kk,a,u,i,l=un(p,mode); return np.concatenate([(B[j]-1-(mod(kk[j],a,i[j],u,l[j],EX[j])-1)-0)/S[j] for j in range(ns)])
for mode,ex in (('nothing changes',0),('foreign light',ns-1),('tilt',ns-1),('both',2*ns-2)):
    best=None
    for k0,a0,i0 in ((.2,8,84),(.2,6.5,81),(.25,7,82),(.3,7,80.5),(.2,10,87)):
        lo=[.1,3,0,65]+[-5]*ex; hi=[.8,20,.8,90]+[5]*ex
        if mode=='foreign light': lo[4:]=[-.5]*ex; hi[4:]=[1]*ex
        if mode=='both': lo[4+ns-1:]=[-.5]*(ns-1); hi[4+ns-1:]=[1]*(ns-1)
        try: z=least_squares(res,[k0,a0,.3,i0]+[.001]*ex,args=(mode,),bounds=(lo,hi),x_scale=[.02,.3,.1,.5]+[.1]*ex)
        except Exception as e: continue
        if best is None or z.cost<best.cost: best=z
    C=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac))); print('%-16s chi2 %.1f for %d points, %d free |'%(mode,2*best.cost,B.size,len(best.x)),'radius ratio %.3f, distance/R %.2f, limb %.2f, tilt %.2f'%tuple(best.x[:4]),'| changes',np.round(best.x[4:],3),'+-',np.round(C[4:],3),flush=True)
    if mode in('foreign light','tilt'): r=best.fun.reshape(ns,-1); print('     chi2 per season',np.round((r**2).sum(1),0))
np.savez(f'seasons_{R}.npz',x=xc,B=B,S=S)
