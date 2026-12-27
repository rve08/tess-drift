# robustness: neighbour flags, scan-angle terms, Tycho-2, bootstrap, wrong-star controls of positions
import numpy as np,pickle
from j102 import *
from scipy.optimize import least_squares
T,V,W=loadt(),loadrv('1121970222222273280'),loadpos('1121970222222273280');o=pickle.load(open('j102.pkl','rb'))
RA,DE=131.9288915279299,71.26014004614552;ra2,de2=131.92894015374594,71.26001586972943
dx=(ra2-RA)*np.cos(np.radians(DE))*3600;dy=(de2-DE)*3600;print('neighbour: %.3f arcsec, PA %.1f'%(np.hypot(dx,dy),np.degrees(np.arctan2(dx,dy))%360))
sep=dx*np.sin(W[:,1])+dy*np.cos(W[:,1])
fl=W[:,5]>0;print('along-scan separation of neighbour (arcsec) flagged/unflagged: ',np.round(np.percentile(abs(sep[fl]),[5,50,95]),2),np.round(np.percentile(abs(sep[~fl]),[5,50,95]),2),(~fl).sum())
def go(W,extra=None,start=(o['tvp'],o['tv']),use='tvp',lab=''):
    j=J(T,V,W,jt=8,jv=.5,jp=.3,extra=extra);b=min((least_squares(j.res,x,args=(use,),x_scale=[.05,.05,100,.2],bounds=([7,0,-3e4,-20],[11,.93,3e4,20])) for x in start),key=lambda r:r.cost);f=j.phys(b.x);r=j.res(b.x,'p')
    A=j.lp(b.x)[:,[0,1,2,3,4]+([] if extra is None else list(range(9,9+extra.shape[1])))];lin=np.sqrt(np.mean(j.sol(A,W[:,3],j.sp)[1]**2))
    print(lab.ljust(34),'n',len(W),'chi2 %.1f'%(2*b.cost),'pos rms %.2f (no orbit %.2f)'%(np.sqrt(np.mean(r**2)),lin),{k:round(float(f[k]),2) for k in('Pyr','e','a_mas','i','skew','node','size','ap_sini','a3_sini','m3','mp','plx')});return b
b=go(W,lab='all');go(W[~fl],lab='only unflagged visits');go(W[fl],lab='only flagged visits')
ex=[sep/.45,(sep/.45)**2,np.sin(2*np.pi*sep/.3),np.cos(2*np.pi*sep/.3)]
go(W,np.array(ex[:2]).T,lab='+ terms sep, sep^2');go(W,np.array(ex).T,lab='+ sep, sep^2, wave in sep')
near=abs(sep)<.25;go(W[near],lab='neighbour < 0.25 along scan');go(W[~near],lab='neighbour > 0.25 along scan')
