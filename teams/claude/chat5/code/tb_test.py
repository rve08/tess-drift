import ctypes,numpy as np,time
L=ctypes.CDLL('/root/work/code/tb.so');dp=np.ctypeslib.ndpointer(np.float64,flags='C');ip=np.ctypeslib.ndpointer(np.int32,flags='C');L.run.argtypes=[dp]+[ctypes.c_double]*4+[ctypes.c_int,ip,dp,dp,dp];L.run.restype=ctypes.c_int
def run(p,t0,ta,tb,h=1/50.,nmax=6000):
    ty=np.zeros(nmax,np.int32);a,b,c=np.zeros(nmax),np.zeros(nmax),np.zeros(nmax);n=L.run(np.ascontiguousarray(p,float),t0,ta,tb,h,nmax,ty,a,b,c);o=np.argsort(a[:n]);return ty[:n][o],a[:n][o],b[:n][o],c[:n][o]
if __name__=='__main__':
    d=np.pi/180
    # 1. two-body limit: constant period and tilt, expected relativistic apsidal rate
    p=[.95,.9,1e-9,7.3153,.08,1.,.3,87.7*d,0,4000,.3,.5,1.,80*d,0];t0=time.time();ty,t,i,dm=run(p,2600,1300,3950);print('eclipses',len(t),round(time.time()-t0,4),'s  tilt spread',np.ptp(i))
    for k in(0,1):x=t[ty==k];print(' type',k,'n',len(x),'mean period',np.diff(x).mean(),'spread of periods (s)',np.ptp(np.diff(x))*86400)
    a=t[ty==0];b=t[ty==1];n=min(len(a),len(b));dd=(b[:n]-a[:n]);w=2*np.pi*3*2.95912208e-4*1.85/(173.1446**2)/(((2.95912208e-4*1.85)*(7.3153/2/np.pi)**2)**(1/3)*(1-.0064));print(' drift of p-s spacing over the run %.1f s; expected from GR rate %.2e rad/orbit: about %.1f s'%((dd[-1]-dd[0])*86400,w,7.3153/np.pi*.08*np.cos(1.+np.pi/2-np.pi/2)*0+abs(7.3153/np.pi*2*.08*np.sin(1.)*w*n*86400/1.)))
    # 2. accuracy: step halving with a real third star
    p=[.95,.9,.7,7.3153,.08,1.,.3,87.7*d,0,4000,.5,.5,1.,60*d,.6];A=run(p,2600,1300,3950,1/50.);B=run(p,2600,1300,3950,1/100.);C=run(p,2600,1300,3950,1/30.);print('step 1/50 vs 1/100: max time difference %.2e s, tilt %.1e deg; 1/30: %.2e s'%(np.abs(A[1]-B[1]).max()*86400,np.abs(A[2]-B[2]).max(),np.abs(C[1]-B[1]).max()*86400),'tilt change over run',A[2][-1]-A[2][0])
