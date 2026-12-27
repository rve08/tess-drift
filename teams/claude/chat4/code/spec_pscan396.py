# Spectra only, TIC 396486931: outer period searched from scratch, 150-3000 d. No eclipse delays used except the fixed inner clock.
import sys; from ext import *; from t3 import S396; from multiprocessing import Pool
S=S396('396486931'); E=Ext(S); tv=S.d.t; sn=np.sin(2*np.pi*((tv-S.c['T0'])/S.c['Pin']%1)); RAT=2.3
def out2(P,h,k,ph): e=h*h+k*k; return outer(tv,P,e,2700+ph*P,np.arctan2(k,h))[0] if e<.85 else None
def f(q,C):
    o=out2(*q[:4]); 
    if o is None or not 5<q[4]<60*1+0 and abs(q[4])>60: return 1e9
    s=[(6587,67.6,q[6]+q[4]*o-q[5]*sn),(5182,7,S.vD(148,q[7]))]
    if C: s.append((4912,0,q[6]-RAT*q[4]*o))
    return E.chi(s)
def job(a):
    P,ph,C=a; b=None
    for w in (0.,np.pi/2,np.pi,3*np.pi/2):
        q0=np.array([P,.55*np.cos(w),.55*np.sin(w),ph,10,50,-16.4,-14.8]); x=f(q0,C); b=(x,q0) if b is None or x<b[0] else b
    r=minimize(f,b[1],args=(C,),method='Nelder-Mead',options=dict(maxiter=500,maxfev=500,initial_simplex=np.vstack([b[1]]+[b[1]+np.eye(8)[i]*d for i,d in enumerate([P*.02,.15,.15,.06,4,1.5,1,1])]))); return r.fun,*r.x
if __name__=='__main__':
    T=1873.; fr=np.arange(1/3000,1/150,.45/T); J=[(1/x,p,True) for x in fr for p in (0,.2,.4,.6,.8)]; print(len(J),'starts',flush=True)
    with Pool(2) as p: R=np.array(p.map(job,J,chunksize=2))
    R=R[np.argsort(R[:,0])]; np.save('pscan396.npy',R); keep=[]
    for r in R:
        if all(abs(np.log(r[1]/k[1]))>.03 for k in keep): keep.append(r)
        if len(keep)>=8: break
    for r in keep: print('P %7.1f e %.2f K_AB %.1f chi2 +%.1f'%(r[1],r[2]**2+r[3]**2,r[5],r[0]-keep[0][0]))
