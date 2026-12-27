"""TIC 441804888: do TESS-only orbits predict Gaia's sky acceleration and its change? Only tilt and orientation are free."""
from lfit import *
t='441804888';r=out[t];S=r['S'];y=S[:,1];x=(S[:,0]-2700)/1000;j=7.;w=1/np.hypot(S[:,2],j)
sol=[]
for P in np.exp(np.linspace(np.log(1500),np.log(20000),90)):
    for e in np.arange(.3,.96,.02):
        for T in np.arange(3100,4300,15.):
            u,v=U(S[:,0],P,e,T);A=np.c_[np.ones_like(x),x,u,v];c,*_=np.linalg.lstsq(A*w[:,None],y*w,rcond=None);z=np.sum(((y-A@c)*w)**2);sol.append((z,P,e,T,np.hypot(c[2],c[3])/499.,np.arctan2(c[2],c[3])))
sol=np.array(sol);z0=sol[:,0].min();print('best',np.round(sol[sol[:,0].argmin()],3));ok=sol[sol[:,0]<z0+9];print('TESS alone (within chi2+9): P %.1f-%.1f yr, e %.2f-%.2f, closest approach BTJD %.0f-%.0f, a sin i %.2f-%.2f AU'%(ok[:,1].min()/365.25,ok[:,1].max()/365.25,ok[:,2].min(),ok[:,2].max(),ok[:,3].min(),ok[:,3].max(),ok[:,4].min(),ok[:,4].max()),len(ok))
def m3(a1,P,M):f=a1**3/(P/365.25)**2;q=np.roots([1,-f,-2*f*M,-f*M*M]);return max(q[np.abs(q.imag)<1e-9].real)
def sky(P,e,T,a1,om,i,tt):
    Mx=2*np.pi*(((tt-T)/P+.5)%1-.5);E=Mx+e*np.sin(Mx)
    for _ in range(80):E-=(E-e*np.sin(E)-Mx)/(1-e*np.cos(E))
    X,Y=a1*(np.cos(E)-e),a1*np.sqrt(1-e*e)*np.sin(E);n2=(2*np.pi/(P/365.25))**2/(1-e*np.cos(E))**3
    p=X*np.cos(om)-Y*np.sin(om);q=(X*np.sin(om)+Y*np.cos(om))*np.cos(i);return np.array([-n2*p,-n2*q])
def gv(a,px):return np.array([float(a['acceleration_ra']),float(a['acceleration_dec'])])/px,np.array([float(a['derivative_acceleration_ra']),float(a['derivative_acceleration_dec'])])/px,np.hypot(float(a['acceleration_ra_error']),float(a['acceleration_dec_error']))/px,np.hypot(float(a['derivative_acceleration_ra_error']),float(a['derivative_acceleration_dec_error']))/px
I=np.radians(np.r_[np.arange(6,91,4),np.arange(94,176,4)]);sub=ok[np.argsort(ok[:,0])][::max(1,len(ok)//500)]
mod=[]
for s in sub:
    for i in I:
        a1=s[4]/np.sin(i);tt=936.875+np.array([-60.,0,60.]);v=sky(s[1],s[2],s[3],a1,s[5],i,tt);mod.append((s[0]-z0,s[1],s[2],s[3],a1,i,*v[:,1],*((v[:,2]-v[:,0])/(120/365.25))))
mod=np.array(mod)
def best(a,jk,ea,ej,full=False):
    A=mod[:,6]+1j*mod[:,7];J=mod[:,8]+1j*mod[:,9];ga,gj=a[0]+1j*a[1],jk[0]+1j*jk[1];o=np.full(len(mod),9e9)
    sa,sj=np.hypot(ea,.07*abs(ga)),np.hypot(ej,.25*abs(gj))               # 7% and 25% allowance: Gaia fits a cubic, the real path is an orbit
    for f in(1,-1):
        AA,JJ=(A,J) if f==1 else (A.conj(),J.conj())
        ph=np.exp(1j*np.angle(ga*AA.conj()/sa**2+gj*JJ.conj()/sj**2));o=np.minimum(o,abs(AA*ph-ga)**2/sa**2+abs(JJ*ph-gj)**2/sj**2)
    c=o+mod[:,0];k=c.argmin();return (c[k],k,c) if full else c[k]
a,jk,ea,ej=gv(acc[t],float(acc[t]['parallax']));c,k,al=best(a,jk,ea,ej,True)
print('Gaia pull |a| %.4f AU/yr2, change |j| %.4f AU/yr3 (+-%.4f)'%(np.hypot(*a),np.hypot(*jk),ej));print('best joint: extra chi2 %.1f for 4 numbers and 2 free angles'%c,'P %.1f yr e %.2f closest approach BTJD %.0f tilt %.0f deg'%(mod[k,1]/365.25,mod[k,2],mod[k,3],np.degrees(mod[k,5])))
q=al<c+4;M=[(m3(mod[n,4],mod[n,1],MM)) for n in np.where(q)[0][:4000] for MM in(1.6,2.,2.4)];print('joint range: P %.1f-%.1f yr e %.2f-%.2f closest approach BTJD %.0f-%.0f tilt %s mass %.2f-%.2f'%(mod[q,1].min()/365.25,mod[q,1].max()/365.25,mod[q,2].min(),mod[q,2].max(),mod[q,3].min(),mod[q,3].max(),sorted({int(round(np.degrees(min(v,np.pi-v)))) for v in mod[q,5]}),min(M),max(M)))
ctl=[]
for tt_,b in acc.items():
    if tt_==t or not b.get('derivative_acceleration_ra') or not b.get('parallax') or float(b['significance'] or 0)<10:continue
    try:ctl.append(best(*gv(b,float(b['parallax']))))
    except Exception:pass
ctl=np.array(ctl);print('wrong stars: %d of %d fit as well'%((ctl<=c).sum(),len(ctl)),'median',np.round(np.median(ctl),1));pickle.dump(dict(sol=sol[sol[:,0].argmin()],joint=mod[k],range=mod[q]),open('j3d.pkl','wb'))
print('inner period in Gaia:',{s:INNER.get(s) for s in X},[ (s,out[s]['P']) for s in X])
