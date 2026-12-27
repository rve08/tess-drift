# What the gravity models say about the coming and past centuries: when do eclipses start and stop, and how far does the pair's stretch swing?
import sys,time,ctypes;sys.path.insert(0,'code')
from tb_pos import *
L_=ctypes.CDLL('/root/work/code/tb_long.so');dp=np.ctypeslib.ndpointer(np.float64,flags='C');L_.evolve.argtypes=[dp]+[ctypes.c_double]*3+[ctypes.c_int,dp];L_.evolve.restype=ctypes.c_int
def evo(p,t0,span,h,n):
    o=np.zeros((n,8));L_.evolve(np.ascontiguousarray(p,float),t0,span,h,n,o);return o
RAD={260502102:(.0367,1.08),141685465:(.069,.464),373915220:(.0547,.67)}   # radius of star 1 / distance, radius ratio (from the disc fits)
yr=lambda t:2014+(np.asarray(t,float)+2457000-2456658.5)/365.25
def ecl(o,t):
    """is there a main (star 1 behind) and a second eclipse? distance on the sky at the two crossings against the sum of the radii"""
    r,k=RAD[t];s=r*(1+k);e,i,w=o[:,1],np.radians(o[:,2]),np.radians(o[:,3]);c=np.abs(np.cos(i))*(1-e*e);return (c/(1-e*np.sin(w))<s),(c/(1+e*np.sin(w))<s)
def window(p,t,span,n=500,h=1/32.):
    R=[]
    for sg in(1,-1):
        o=evo(p,2600.,sg*span*365.25,h,n);a,b=ecl(o,t);any_=a|b;j=np.where(~any_)[0];R.append(float(yr(o[j[0],0])) if len(j) else np.nan)
    return R   # first year without any eclipse in the future, and going back
if __name__=='__main__':
    t0=time.time()
    for t in (260502102,141685465,373915220):
        r=pickle.load(open(f'out/pos_{t}_{t}.pkl','rb'));b=r['best'][0];S=setup(t,PR[t],'both',TBP);S.inner=list(b[3]);p=S.el(S.expand(b[2]));o=evo(p,2600.,365.25*2000,1/32.,1000);a,c=ecl(o,t);print(t,'window',np.round(window(p,t,1500),0),'e now %.3f'%o[0,1],'2000 yr: e %.3f-%.3f'%(o[:,1].min(),o[:,1].max()),'tilt %.1f-%.1f'%(o[:,2].min(),o[:,2].max()),'mutual %.1f-%.1f'%(o[:,4].min(),o[:,4].max()),'share of time with eclipses %.2f'%((a|c).mean()),round(time.time()-t0),'s',flush=True)
