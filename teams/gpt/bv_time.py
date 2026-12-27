from bv_light import *
from scipy.interpolate import CubicSpline
from scipy.signal import savgol_filter
import csv
D=86400
P=2.68239
T=1500+.292*P
def scatter(a):return 1.4826*np.median(abs(a-np.median(a)))
def tasks(raw=False,ffi=False,window=.38):
    for s,x,y,c in light(raw,ffi):
        n=np.rint((x-T)*2/P).astype(int)
        for k in np.unique(n):
            t=T+k*P/2
            j=abs(x-t)<window
            u=x[j]-t
            if len(u)<16 or min(sum(u<-.155),sum(u>.155))<3 or min(sum((u*q>.045)&(u*q<.14)) for q in [-1,1])<2:continue
            yield s,k,u,y[j],c
def solve(raw=False,ffi=False,window=.38):
    L=list(tasks(raw,ffi,window))
    prof=[lambda z:np.exp(-.69*abs(z/.12)**2.4)]*2
    for it in range(4):
        rows=[];spl=[[],[]]
        for s,k,u,y,c in L:
            grid=u[:,None]+(np.arange(15)-7)*c/15/D
            h=prof[k%2]
            sig=max(.0001,scatter(np.diff(y[abs(u)>.22]))/np.sqrt(2))
            def res(z):
                return np.polyval(z[2:],u)-z[1]*h(grid-z[0]).mean(1)-y
            guess=least_squares(res,[0,.06,0,0,1]).x
            fit=least_squares(res,guess,loss='soft_l1',f_scale=sig*3)
            z=fit.x
            if abs(z[0])>.065 or z[1]<.005:continue
            w=np.linalg.pinv(fit.jac)[0]
            rr=res(z)
            block=np.bincount(np.floor((u+.5)/.04).astype(int),weights=w*rr)
            err=np.hypot(15,D*max(np.linalg.norm(block),np.linalg.norm(w)*max(sig,scatter(rr))))
            rows.append([s,k,T+k*P/2+z[0],z[0]*D,err,z[1],scatter(rr)])
            if s>=61:spl[k%2].append((abs(u-z[0]),(np.polyval(z[2:],u)-y)/z[1]))
        for i in [0,1]:
            x,y=np.hstack(spl[i])
            g=np.arange(0,.351,.004)
            v=np.array([np.median(y[abs(x-a)<.004]) if a<.30 else 0 for a in g])
            v=gaussian_filter1d(v,1)
            v*=np.clip((.3-g)/.05,0,1)
            f=CubicSpline(np.r_[-g[:0:-1],g],np.r_[v[:0:-1],v]/v[0])
            prof[i]=lambda x,f=f:f(np.clip(x,-.34,.34))
    return np.array(rows)
if __name__=='__main__':
    for name,args in [('main',()),('raw',(True,)),('ffi',(False,True)),('short',(False,False,.31))]:
        a=solve(*args)
        np.savetxt('bv_'+name+'.csv',a,delimiter=',',header='sector,halfcycle,btjd,late,err,depth,mad',comments='')
        print(name,len(a))
        for s in np.unique(a[:,0]):
            line=[]
            for i in (0,1):
                r=a[(a[:,0]==s)&(a[:,1]%2==i)]
                line.extend([round(np.mean(r[:,3])),round(scatter(r[:,3])),round(np.median(r[:,4]))])
            print(int(s),*line,line[3]-line[0],flush=True)
