"""Direct three-body integration (own DOP853) for the hierarchical triple
TIC 349202681, with osculating inner-orbit element extraction.

Units: AU, yr, Msun.  z is the line of sight (towards the observer); the
element convention is the one used by why_model.depths (u=omega+f, z=r sin i sin u).
"""
from __future__ import annotations
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G = 4*np.pi**2
DEG=np.pi/180.0

# Basic measured/derived quantities (all explicit so alternatives can be scanned)
M1=2.2747
M2=1.23255
M3=0.585
M12=M1+M2
MTOT=M12+M3
PIN_D=9.04079
POUT_D=228.1437
EIN=0.1400273
EOUT=0.4177752
IOUT=88.6020*DEG
OMOUT=75.8144*DEG
WOUT=24.7832*DEG
TPOUT_BTJD=94.98772-1802.5
TREF=2967.81319


def E_from_M(M,e):
    M=np.mod(M,2*np.pi); E=M+e*np.sin(M)
    for _ in range(20):
        d=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E-=d
        if np.max(np.abs(d))<1e-13: break
    return E


def elements_to_rv(a,e,i,Om,om,M):
    """Standard Rz(Om)Rx(i)Rz(om), M can array. Returns pos,vel arrays."""
    M=np.asarray(M,float)
    E=E_from_M(M,e)
    x=a*(np.cos(E)-e); y=a*np.sqrt(1-e*e)*np.sin(E)
    fac=np.sqrt(G*(M1+M2)) if False else None  # caller supplies via mu below
    # velocity in perifocal: n*a/sqrt(1-e^2) * (-sinE, sqrt(1-e^2) cosE,0)
    # caller fills velocity via _rv; this helper is retained for a= generic with mu in closure
    raise NotImplementedError


def elements_to_state(a,e,i,Om,om,M,mu):
    M=np.asarray(M,float); E=E_from_M(M,e)
    cE=np.cos(E); sE=np.sin(E)
    rpf=np.stack([a*(cE-e), a*np.sqrt(1-e*e)*sE, np.zeros_like(E)],axis=-1)
    n=np.sqrt(mu/a**3)
    fac=n*a/(1.0-e*cE)
    vpf=np.stack([-fac*sE, fac*np.sqrt(1-e*e)*cE, np.zeros_like(E)],axis=-1)
    # Standard Rz(Om) Rx(i) Rz(om)
    def rz(t):
        c,s=np.cos(t),np.sin(t); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    def rx(t):
        c,s=np.cos(t),np.sin(t); return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
    R=rz(Om)@rx(i)@rz(om)
    return rpf@R.T, vpf@R.T


def outer_state_at(t):
    a=(MTOT*(POUT_D/365.25)**2)**(1/3)
    mu=G*MTOT
    M=2*np.pi*(t-TPOUT_BTJD)/POUT_D
    return elements_to_state(a,EOUT,IOUT,OMOUT,WOUT,M,mu)[0][0], elements_to_state(a,EOUT,IOUT,OMOUT,WOUT,M,mu)[1][0],a


def initial_states(tref=TREF, Omega_in=0.0, omega_in=132.8138*DEG, i_in=88.017*DEG,
                   e_in=EIN, P_in=PIN_D, m1=M1,m2=M2,m3=M3,
                   p_out=POUT_D, e_out=EOUT, i_out=IOUT, Om_out=OMOUT, w_out=WOUT, tp_out=TPOUT_BTJD,
                   flip_outer=False, M_in_ref=None):
    """Return inertial states (r1,r2,r3,v1,v2,v3) at tref.

    Inner elements are specified by i_sky, omega_sky and a free node Omega_in.
    The outer vector R is from the inner COM to the third star.
    """
    Mt=m1+m2+m3
    a_in=((m1+m2)*(P_in/365.25)**2)**(1/3)
    if M_in_ref is None:
        M_in=2*np.pi*(tref-(-3.194419338966923-1802.5))/P_in  # Gaia inner periastron
    else:
        M_in=M_in_ref
    rrel,vrel=elements_to_state(a_in,e_in,i_in,Omega_in,omega_in,M_in,G*(m1+m2))
    rb=-(m3/Mt)*np.array([0,0,0])  # COM origin, will add outer
    r1=-(m2/(m1+m2))*rrel; r2=(m1/(m1+m2))*rrel
    v1=-(m2/(m1+m2))*vrel; v2=(m1/(m1+m2))*vrel
    # outer relative inner COM -> third
    ww=w_out+(np.pi if flip_outer else 0.0)
    tpp=tp_out+(p_out/2 if flip_outer else 0.0)
    a_out=(Mt*(p_out/365.25)**2)**(1/3)
    Mout=2*np.pi*(tref-tpp)/p_out
    R,V=elements_to_state(a_out,e_out,i_out,Om_out,ww,Mout,G*Mt)
    r3=rb+(m1+m2)/Mt*R; r2=r2+rb-(m3/Mt)*R; r1=r1+rb-(m3/Mt)*R
    v3=(m1+m2)/Mt*V; v2=v2-(m3/Mt)*V; v1=v1-(m3/Mt)*V
    return np.r_[r1,r2,r3,v1,v2,v3].astype(float)


def rhs(t,y,m1=M1,m2=M2,m3=M3):
    rr=y[:9].reshape(3,3); vv=y[9:].reshape(3,3)
    d=r3z=None
    a=np.zeros((3,3)); ms=[m1,m2,m3]
    for i in range(3):
        for j in range(3):
            if i==j: continue
            d=rr[j]-rr[i]; dist=np.linalg.norm(d)
            a[i]+=G*ms[j]*d/dist**3
    return np.r_[vv.ravel(),a.ravel()]


def inner_elements(y,m1=M1,m2=M2):
    rr=y[:9].reshape(3,3); vv=y[9:].reshape(3,3)
    r=rr[1]-rr[0]; v=vv[1]-vv[0]; mu=G*(m1+m2)
    h=np.cross(r,v); hn=np.linalg.norm(h)
    ev=np.cross(v,h)/mu-r/np.linalg.norm(r); e=np.linalg.norm(ev)
    inc=np.arccos(np.clip(h[2]/hn,-1,1))
    # node vector n = zhat x h
    nvec=np.array([-h[1],h[0],0.0]); nn=np.linalg.norm(nvec)
    if nn>1e-15:
        Om=np.arctan2(nvec[1],nvec[0])% (2*np.pi)
        cosw=np.dot(nvec,ev)/(nn*e) if e>0 else 0
        sinw=np.dot(np.cross(nvec,ev),h)/(nn*e*hn) if e>0 else 0
        om=np.arctan2(sinw,cosw)
    else:
        Om=0.; om=np.arctan2(ev[1],ev[0])
    return dict(e=float(e),i=float(inc),Omega=float(Om),omega=float(om),a=float(1/(2/np.linalg.norm(r)-np.linalg.norm(v)**2/mu)))


def integrate(y0, t0, t1, dt_out=10.0, rtol=3e-10, atol=1e-12, max_step=0.7):
    """Integrate from t0 to t1 (days; can be backwards), sampling every dt_out days."""
    n=int(abs(t1-t0)/dt_out)+1
    te=np.linspace(t0,t1,n)
    sol=solve_ivp(rhs,(t0,t1),y0,t_eval=te,method='DOP853',rtol=rtol,atol=atol,max_step=max_step)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.t, sol.y.T


def _accel3(y,m1=M1,m2=M2,m3=M3):
    """Accelerations for the three bodies, unrolled for speed."""
    r1=y[0:3]; r2=y[3:6]; r3=y[6:9]
    d12=r2-r1; d13=r3-r1; d23=r3-r2
    q12=(np.dot(d12,d12))**-1.5
    q13=(np.dot(d13,d13))**-1.5
    q23=(np.dot(d23,d23))**-1.5
    a1=G*(m2*d12*q12+m3*d13*q13)
    a2=G*(-m1*d12*q12+m3*d23*q23)
    a3=G*(-m1*d13*q13-m2*d23*q23)
    return np.r_[a1,a2,a3]


def leapfrog(y0,t0,t1,dt_out=10.0,dt=0.08):
    """Fixed-step kick-drift-kick leapfrog (symplectic).  dt is signed or will
    be signed from t1-t0; units are days.  Returns times and states at roughly
    dt_out spacing, always including the endpoints."""
    total=t1-t0
    if total==0: return np.array([t0]),np.array([y0])
    sgn=1.0 if total>0 else -1.0
    nsteps=max(1,int(np.ceil(abs(total)/abs(dt))))
    h=sgn*abs(total)/nsteps       # days, for output times
    hy=h/365.25                   # yr, consistent with AU/yr velocities
    stride=max(1,int(round(abs(dt_out)/abs(h))))
    y=np.array(y0,float,copy=True)
    t=t0
    ts=[t]; ys=[y.copy()]
    a=_accel3(y)
    for k in range(nsteps):
        y[9:]+=0.5*hy*a
        y[:9]+=hy*y[9:]
        a=_accel3(y)
        y[9:]+=0.5*hy*a
        t+=h
        if (k+1)%stride==0 or k==nsteps-1:
            ts.append(t); ys.append(y.copy())
    return np.array(ts), np.array(ys)


def energy(y,m1=M1,m2=M2,m3=M3):
    rr=y[:9].reshape(3,3); vv=y[9:].reshape(3,3); ms=[m1,m2,m3]
    t=0.5*sum(ms[i]*np.dot(vv[i],vv[i]) for i in range(3))
    u=-G*sum(ms[i]*ms[j]/np.linalg.norm(rr[i]-rr[j]) for i in range(3) for j in range(i+1,3))
    return t+u


def rates_from_times(ts, ys, tmax=None, tmin=None, m1=M1,m2=M2):
    els=[inner_elements(y) for y in ys]
    t=np.array(ts);
    mask=(t>=tmin if tmin is not None else np.ones(len(t),bool))&(t<=tmax if tmax is not None else np.ones(len(t),bool))
    t=t[mask]
    om=np.unwrap(np.array([x['omega'] for x in els])[mask])
    inc=np.array([x['i'] for x in els])[mask]; ecc=np.array([x['e'] for x in els])[mask]
    A=np.c_[np.ones(len(t)),t]
    def slope(y): return np.linalg.lstsq(A,y,rcond=None)[0][1]
    return dict(omega_dot=slope(om)*365.25*180/np.pi, inc_dot=slope(inc)*365.25*180/np.pi,
                e_dot=slope(ecc)*365.25, omega_range=(om.min()*180/np.pi,om.max()*180/np.pi),
                inc_range=(inc.min()*180/np.pi,inc.max()*180/np.pi), e_range=(ecc.min(),ecc.max()))
