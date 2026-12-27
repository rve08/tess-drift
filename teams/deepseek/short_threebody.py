"""Coplanar Newtonian three-body check for TIC 249892331."""
from __future__ import annotations
import numpy as np
from scipy.integrate import solve_ivp

G=2.959122082855911e-4
CSUN=499.004784

def run(M1,M2,M3,PIN,POUT,T=1000,verbose=True,eout=0.0):
    MT=M1+M2+M3; mi=M1+M2
    a=(G*mi*(PIN/(2*np.pi))**2)**(1/3); ao=(G*MT*(POUT/(2*np.pi))**2)**(1/3)
    # inner relative vector along x; outer relative to inner COM at angle .7
    r12=np.array([a,0.]); v12=np.array([0.,np.sqrt(G*mi/a)])
    # eout>0: start at outer apastron; the inner orbit is still circular.
    rorb=ao*(1+eout) if eout>0 else ao
    vorb=np.sqrt(G*MT*ao*(1-eout**2))/rorb if eout>0 else np.sqrt(G*MT/ao)
    th=.7; r3=np.array([rorb*np.cos(th),rorb*np.sin(th)]); v3=np.array([-np.sin(th),np.cos(th)])*vorb
    r1cm=-M3/MT*r3; r2cm=r1cm; r3cm=mi/MT*r3
    r1=r1cm+M2/mi*r12; r2=r1cm-M1/mi*r12; r3=r3cm
    v1cm=-M3/MT*v3; v2cm=v1cm; v3cm=mi/MT*v3
    v1=v1cm+M2/mi*v12; v2=v1cm-M1/mi*v12; v3=v3cm
    y0=np.r_[r1,r2,r3,v1,v2,v3]
    def rhs(t,y):
        pos=np.array([y[0:2],y[2:4],y[4:6]]); v=[y[6:8],y[8:10],y[10:12]]; mm=[M1,M2,M3]; acc=[]
        for i in range(3):
            ai=np.zeros(2)
            for j in range(3):
                if j!=i:
                    d=pos[j]-pos[i]; ai += G*mm[j]*d/(np.linalg.norm(d)**3)
            acc.append(ai)
        return np.r_[v[0],v[1],v[2],acc[0],acc[1],acc[2]]
    def ev(t,y):return y[0]-y[2]
    ev.direction=0; ev.terminal=False
    sol=solve_ivp(rhs,[0,T],y0,method='DOP853',events=ev,rtol=1e-10,atol=1e-11,dense_output=True,max_step=.08)
    te=sol.t_events[0]; yy=sol.sol(te); ycm=(M1*yy[1]+M2*yy[3])/(M1+M2); tobs=te+ycm*CSUN/86400
    n=np.arange(len(te)); co=np.polyfit(n,te,1); oc_geom=(te-np.polyval(co,n))*86400
    co2=np.polyfit(n,tobs,1);oc=(tobs-np.polyval(co2,n))*86400
    # separate using sign of y1-y2 probably which star in front
    sets=[]
    for sign in [1,-1]:
        idx=np.where(np.sign(yy[1]-yy[3])==sign)[0]; tt=tobs[idx]; nn=np.arange(len(tt));cc=np.polyfit(nn,tt,1);z=(tt-np.polyval(cc,nn))*86400;sets.append(z)
    if verbose:print(f'M {M1},{M2},{M3} Pin {PIN} Pout {POUT}: a_in {a:.4f} a_out {ao:.4f}; N {len(te)}; geom rms {np.std(oc_geom):.1f} range {np.ptp(oc_geom):.1f}; LT rms {np.std(oc):.1f} range {np.ptp(oc):.1f}; sets rms {[round(float(np.std(z)),1) for z in sets]} ranges {[round(float(np.ptp(z)),1) for z in sets]}')
    return tobs,oc

if __name__=="__main__":
    for masses in [(1.25,1.25,2.3),(1.5,1.5,2.5),(1.25,1.25,1.0)]:
        run(*masses,3.0162,190.3)
