# check of the turning speed with real gravity: pair + third body, point masses
import sys,ctypes as C,numpy as np;sys.path.insert(0,'/home/claude/rv/tri');import tri,lc
L3=C.CDLL('/home/claude/rv/tri/nb3.so')
for n in('setup','positions','events'): getattr(L3,n).argtypes=getattr(lc.L,n).argtypes
tri.L=L3
for i1,i2,dO in((102.6,114.,20.),(77.4,114.,60.)):
    p=np.array([1.7,1.6,3.3,2.2542755,2800.,0,0,np.radians(i1),283.5,2850.,.4,0,np.radians(i2),np.radians(dO)]);tri.setup(p,2800.,5200.,.04)
    def inc(t0): 
        t=np.linspace(t0,t0+2.2542755,60);x=tri.positions(t);r=x[:,3:6]-x[:,0:3];h=np.cross(r[:-1],r[1:]).mean(0);return h/np.linalg.norm(h)
    a,b=inc(2805.),inc(2805.+283.5*8);iy=np.degrees(np.arccos([a[2],b[2]]));cm=np.cos(p[7])*np.cos(p[12])+np.sin(p[7])*np.sin(p[12])*np.cos(p[13]);om=.75*360*2.2542755/283.5**2*(.5)/(1-.16)**1.5*365.25;print('n-body tipping %.3f deg/yr, formula %.3f'%((iy[1]-iy[0])/(283.5*8/365.25),om*cm*np.sin(p[12])*np.sin(p[13])))
