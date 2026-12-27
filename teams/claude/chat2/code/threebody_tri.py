import numpy as np,ctypes as C,os
D=os.path.dirname(os.path.abspath(__file__));L=C.CDLL(D+'/nb.so');dp=C.POINTER(C.c_double);ip=C.POINTER(C.c_int)
def P(a):return a.ctypes.data_as(dp)
L.setup.argtypes=[dp]+[C.c_double]*4;L.events.argtypes=[C.c_int,ip,ip,dp,dp,dp,dp];L.rvs.argtypes=[C.c_int,dp,C.c_int,dp];L.positions.argtypes=[C.c_int,dp,dp]
TREF=2800.
def setup(p,tmin=-1830.,tmax=3600.,h=.4):p=np.array(p,float);L.setup(P(p),TREF,tmin,tmax,h)
def events(I,J,t,win,sg):
    I=np.array(I,np.int32);J=np.array(J,np.int32);t=np.array(t,float);win=np.array(win,float);sg=np.array(sg,float);o=np.zeros((len(t),5));L.events(len(t),I.ctypes.data_as(ip),J.ctypes.data_as(ip),P(t),P(win),P(sg),P(o));return o
def rvs(t,b=0):t=np.array(t,float);o=np.zeros(len(t));L.rvs(len(t),P(t),b,P(o));return o
def positions(t):t=np.array(t,float);o=np.zeros((len(t),9));L.positions(len(t),P(t),P(o));return o
