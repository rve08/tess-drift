from tilt_pos import *
from scipy.stats import binned_statistic
ep,Q,lag=eclipse_clock()
def get_data():
    a=[];b=[]
    for s,t,y in light():
        phi=(t-ep-lag*outer(t)[-1])/Q
        for seq,arr in enumerate((a,b)):
            x=((phi+.25-(.5+.043/Q)*seq)%.5-.25)*Q
            j=(np.rint(phi*2).astype(int)%2==seq)&(abs(x)<.23)
            h=y[j]/np.median(y[j][abs(x[j])>.17])
            arr.extend(zip(abs(x[j]),h))
    x=np.arange(.001,.20,.002)
    v=np.array([binned_statistic(*np.array(r).T,statistic='median',bins=np.arange(0,.201,.002))[0] for r in [a,b]])
    return x,v
x,v=get_data()
def intensity(d,r1,r2,limb):
    rad=(np.arange(100)+.5)/100
    w=rad*(1-limb*(1-np.sqrt(1-rad**2)))
    z=rad*r1
    frac=np.arccos(np.clip((z*z+d[:,None]**2-r2*r2)/(2*z*d[:,None]),-1,1))/np.pi
    return frac@w/w.sum()
def run(low,high,limbs,third=0):
    def resid(q):
        r1,r2,cosi,f,b0,b1=q
        d=np.hypot(np.sin(2*np.pi*x/Q),cosi*np.cos(2*np.pi*x/Q))
        pri=(1-third)*(1-f)*intensity(d,r1,r2,limbs[0])
        sec=(1-third)*f*intensity(d,r2,r1,limbs[1])
        return (np.array([1+b0*(x*x-.04)-pri,1+b1*(x*x-.04)-sec])-v).ravel()
    fits=[]
    for ini in [[.19,.065,.03,.025],[.12,.15,.15,.5],[.09,.19,.15,.5],[.16,.16,.22,.3]]:
        lo=[.02,.02,.0001,low,-.1,-.1];hi=[.4,.4,.4,high,.1,.1]
        f=least_squares(resid,np.clip(ini+[0,0],lo,hi),bounds=(lo,hi),diff_step=.0001,max_nfev=300)
        if f.success:fits.append(f)
    best=min(fits,key=lambda a:a.cost)
    print(low,high,limbs,third,np.round(best.x,4),round(np.sqrt(np.mean(best.fun**2)),5))
for limb in [(.5,.6),(.2,.3),(.8,.8)]:
    for low,high in [(0,.25),(.25,.95)]:run(low,high,limb)
for third in [.3,.6]:
    for low,high in [(0,.25),(.25,.95)]:run(low,high,(.5,.6),third)


