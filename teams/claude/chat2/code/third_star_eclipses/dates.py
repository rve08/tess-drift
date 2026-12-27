"""line-up dates of the outer orbit with errors, from Gaia's own error table"""
import json,sys,numpy as np
Z0=2457936.875-2457000   # Gaia's orbit times count from 2017.5
g=lambda x:float(x) if x not in('',None,'null','NaN','nan') else np.nan
CK=['ra','dec','parallax','pmra','pmdec','a','w','O','i','e','P','T']
def conj(P,e,w,T):
    """times of w+v = 90 and 270 degrees"""
    o=[]
    for f in(np.pi/2-w,3*np.pi/2-w):
        E=2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2));o.append(T+((E-e*np.sin(E)+np.pi)%(2*np.pi)-np.pi)*P/2/np.pi)
    return o
def draws(r,n=1000,seed=1):
    P,e,w,T=g(r['period']),g(r['eccentricity']),np.radians(g(r['arg_periastron'])),g(r['t_periastron'])
    s=np.array([g(r['arg_periastron_error'])*np.pi/180,g(r['eccentricity_error']),g(r['period_error']),g(r['t_periastron_error'])])
    if not np.isfinite(w): w=0.
    if not np.isfinite(e): e=0.
    s=np.where(np.isfinite(s),s,0);C=np.eye(4);co=r.get('correlations');typ=r['solution_type'];src='no table'
    if co and typ in('Orbital','OrbitalAlternative'):
        c=np.array([g(x.strip()) for x in co.strip('()').split(',')])
        if len(c)==66:
            M=np.eye(12);k=0
            for j in range(1,12):
                for i in range(j): M[i,j]=M[j,i]=c[k];k+=1
            ix=[6,9,10,11];C=np.nan_to_num(M[np.ix_(ix,ix)]);np.fill_diagonal(C,1);src='table'
    S=C*np.outer(s,s);v,U=np.linalg.eigh(S);z=np.random.default_rng(seed).normal(size=(n,4))*np.sqrt(np.maximum(v,0))@U.T
    if src=='no table' and s[0]>0 and s[3]>0:   # direction and time of closest approach move together: the line-up date is much better known than each
        z[:,0]=z[:,3]/s[3]*s[0]
    return P,e,w,T,w+z[:,0],np.clip(e+z[:,1],0,.98),P+z[:,2],T+z[:,3],src
def windows(r,t0=1300.,t1=4750.):
    """(BTJD, error, kind 0/1) of every line-up between t0 and t1"""
    P,e,w,T,wd,ed,Pd,Td,src=draws(r);a=conj(P,e,w,T);b=conj(Pd,ed,wd,Td);O=[]
    for k in(0,1):
        d=(b[k]-a[k]);d=d-np.round(d/Pd)*Pd
        for n in range(int(np.floor((t0-Z0-a[k])/P)),int(np.ceil((t1-Z0-a[k])/P))+1):
            t=a[k]+n*P+Z0
            if t0<t<t1: O.append((t,1.4826*np.median(abs(d+n*(Pd-P)-np.median(d+n*(Pd-P)))),k,n))
    return sorted(O),src
