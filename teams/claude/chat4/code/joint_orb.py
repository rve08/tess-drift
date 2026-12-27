# claude4, job 3: TIC 396486931. Eclipse times (my own) and Gaia velocities on one outer orbit.
import json,csv,numpy as np,zipfile,io
from scipy.optimize import least_squares
from timing import P as PIN,T0
C=299792.458; U='/mnt/user-data/uploads/tess-drift/'
M=json.load(open('times_mine.json')); M['p86']=[3649.2,49.5,6.,23,1.]; M['s86']=[3648.5,-30.,20.,20,1.]      # sector 86: mean of QLP and TESS-SPOC minus their offset in overlapping sectors
K_=sorted(M,key=lambda k:(k[0],int(k[1:])))
ty=np.array([k[0]=='s' for k in K_]); sec=np.array([int(k[1:]) for k in K_]); t=np.array([M[k][0] for k in K_]); y=np.array([M[k][1] for k in K_]); e0=np.hypot([M[k][2] for k in K_],5.)
R=sorted([r for r in csv.DictReader(open(U+'teams/claude/rvs_all.csv')) if r['tic']=='396486931' and r['valid']=='true'],key=lambda r:float(r['t_btjd_tdb']))
tv=np.array([float(r['t_btjd_tdb']) for r in R]); v=np.array([float(r['rv_kms']) for r in R]); ev=np.array([float(r['rv_err_kms']) for r in R]); vb=np.array([float(r['vbroad']) for r in R])
from scan import angles
A_=angles('572053398603065728'); th=np.array([A_[r['transit_id']][0] for r in R])
th[np.abs(tv-407.457)<.01]=np.nan
PA=134.6; cs=np.cos(np.radians(th-PA))
def kep(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi; E=M+e*np.sin(M)
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def Lb(tt,P,e,Tp):                       # delay (s) = a*X + b*Y ; velocity of the pair (km/s) = a*dX + b*dY
    n=2*np.pi/P; E=kep(n*(tt-Tp),e); q=np.sqrt(1-e*e); d=1-e*np.cos(E); k=C*n/86400
    return np.cos(E)-e,q*np.sin(E),-np.sin(E)*k/d,q*np.cos(E)*k/d
def inner(L,oc,H=1):                       # inner orbit at the phase corrected for the delay
    ph=2*np.pi*(tv-oc/86400-T0['p'])/PIN['p']; return [f(h*ph) for h in range(1,H+1) for f in(np.sin,np.cos)]
TM=2700.
