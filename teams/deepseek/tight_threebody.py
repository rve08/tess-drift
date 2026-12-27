"""Simple coplanar Newtonian three-body check for TIC 445629492."""
from __future__ import annotations
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

G=2.959122082855911e-4 # AU^3 / (Msun day^2)
M1=1.54; M2=1.72; M3=.75; MT=M1+M2+M3
PIN=7.985; POUT=109.0; CSUN=499.004784 # light seconds per AU

def initial():
    mi=M1+M2
    a=(G*mi*(PIN/(2*np.pi))**2)**(1/3); ao=(G*MT*(POUT/(2*np.pi))**2)**(1/3)
    # inner relative vector along x, outer relative to inner COM along arbitrary angle
    r12=np.array([a,0.]); v12=np.array([0.,np.sqrt(G*mi/a)])
    th=.7; r3=np.array([ao*np.cos(th),ao*np.sin(th)]); v3=np.array([-np.sin(th),np.cos(th)])*np.sqrt(G*MT/ao)
    r1cm=-M3/MT*r3; r2cm=r1cm; r3cm=mi/MT*r3
    r1=r1cm+M2/mi*r12; r2=r1cm-M1/mi*r12; r3=r3cm
    v1cm=-M3/MT*v3; v2cm=v1cm; v3cm=mi/MT*v3
    v1=v1cm+M2/mi*v12; v2=v1cm-M1/mi*v12; v3=v3cm
    return a,ao,np.r_[r1,r2,r3,v1,v2,v3]

def rhs(t,y):
    r=[y[0:2],y[2:4],y[4:6]]; v=[y[6:8],y[8:10],y[10:12]]; a=[]
    pos=np.array(r)
    for i in range(3):
        ai=np.zeros(2)
        for j in range(3):
            if j!=i:
                d=pos[j]-pos[i]; ai += G*[M1,M2,M3][j]*d/(np.linalg.norm(d)**3)
        a.append(ai)
    return np.r_[v[0],v[1],v[2],a[0],a[1],a[2]]

def main():
    a,ao,y0=initial(); print("a_in",a,"a_out",ao,"ratio",a/ao,"light-time pair amp",ao*M3/MT*CSUN)
    # dx = x1-x2; observe eclipses whenever projected inner separation x crosses 0.
    def ev(t,y): return y[0]-y[2]
    ev.direction=0; ev.terminal=False
    sol=solve_ivp(rhs,[0,800],y0,method='DOP853',events=ev,rtol=1e-11,atol=1e-12,dense_output=True,max_step=.2)
    te=sol.t_events[0]; print('n events',len(te),'solver nfev',sol.nfev)
    # include light-time using pair centre of mass y coordinate at emission
    yy=sol.sol(te); ycm=(M1*yy[1]+M2*yy[3])/(M1+M2); tobs=te+ycm/86400*CSUN # wait ycm AU /c days = ycm*CSUN/86400
    # avoid double factor: CSUN sec/AU, ycm AU -> sec; /86400 -> days
    tobs=te+ycm*CSUN/86400.0
    # classify alternating? fit linear to all geometric conjunctions (P/2)
    n=np.arange(len(te)); co=np.polyfit(n,te,1); oc_geom=(te-np.polyval(co,n))*86400
    co2=np.polyfit(n,tobs,1); oc=(tobs-np.polyval(co2,n))*86400
    print('geometric O-C range/rms',np.ptp(oc_geom),np.std(oc_geom),'with LT',np.ptp(oc),np.std(oc))
    # fit sinus at POUT plus linear to O-C (geometric), and to tobs
    for name,z in [('geom',oc_geom),('light',oc)]:
        X=np.column_stack([np.ones(len(te)),te-te.mean(),np.cos(2*np.pi*te/POUT),np.sin(2*np.pi*te/POUT)]);c=np.linalg.lstsq(X,z,rcond=None)[0];rr=z-X@c
        print(name,'amp s',np.hypot(c[2],c[3]),'rms',rr.std(),'range',np.ptp(z))

if __name__=="__main__": main()
