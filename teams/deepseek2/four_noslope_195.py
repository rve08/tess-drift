import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
import four_data as fd
import four_timing as ft
for tic in ['195335089']:
 sp=ft.SPEC[tic]; secs=fd.load(tic); print('TIC',tic)
 out={}
 for lab in ['A','B']:
  P=sp['P'+lab];cs=sp['c'+lab];PO=sp['PB' if lab=='A' else 'PA'];co=sp['cB' if lab=='A' else 'cA']
  for typ,c in zip(['p','s'],cs):
   grid,vals,nt=ft.build_u_template(secs,P,c,PO,co); rows=[]
   for z in secs:
    ph=(z['t']/P)%1; u=((ph-c+.5)%1)-.5; m=np.abs(u)<ft.W; pho=(z['t']/PO)%1
    for cc in co: m &= ft.circ_dist(pho,cc)>ft.WM
    uu=u[m];yy=z['y'][m]-1
    def prof(d):
     T=np.interp(uu-d,grid,vals);A=np.c_[np.ones_like(uu),T];q,*_=np.linalg.lstsq(A,yy,rcond=None);return q,yy-A@q
    ds=np.linspace(-.035,.035,141);chis=[np.sum(prof(d)[1]**2) for d in ds];d0=ds[np.argmin(chis)];res=minimize_scalar(lambda d:np.sum(prof(d)[1]**2),bounds=(d0-.001,d0+.001),method='bounded');delta=res.x;q,r=prof(delta);rms=r.std();dd=.001;curv=(np.sum(prof(delta+dd)[1]**2)+np.sum(prof(delta-dd)[1]**2)-2*np.sum(r*r))/dd**2;err=rms*np.sqrt(2/max(curv,1e-30));rows.append((z['sector'],delta,err,rms,q[1],len(uu)))
   print(lab,typ,'deltas',[(r[0],round(r[1],6),round(r[2],6),round(r[4],3),r[5]) for r in rows]);out[(lab,typ)]=rows
 # combine p/s with own ephemeris separate
 for lab in ['A','B']:
  P=sp['P'+lab]; cs=sp['c'+lab]; rp=out[(lab,'p')];rs=out[(lab,'s')];
  # match sectors and nrep from p
  rr=[]
  for q1,q2 in zip(rp,rs):
   sec,d1,e1,rms1,amp1,n1=q1;_,d2,e2,rms2,amp2,n2=q2; nrep=int(round(2690/P)); # placeholder
  print(' lab',lab)
