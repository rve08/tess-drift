from pathlib import Path
import numpy as np,csv,collections
from astropy.timeseries import BoxLeastSquares
D=Path('../deepseek/cache/kill_dark_disc')
def read(name):return list(csv.DictReader(x for x in open(D/(name+'.csv')) if not x.startswith('#')))
def nightly():
    raw=read('asassn')
    good=[r for r in raw if int(r['quality'])==0 and 0<float(r['mag_err'])<.1 and int(r['detected'])]
    c=np.array([r['camera'] for r in good])
    f,e,t=np.array([[float(r[k]) for k in ('flux','flux_err','bjd')] for r in good]).T
    t-=2450000
    for i in np.unique(c):
        w=c==i
        n=np.median(f[w])
        print(i,sum(w),min(t[w]),max(t[w]),n)
        f[w]/=n;e[w]/=n
    print(len(raw),len(good))
    a=[]
    for j in np.unique(t.astype(int)):
        w=t.astype(int)==j
        a.append([np.mean(t[w]),np.median(f[w]),np.sqrt(np.sum(e[w]**2))/sum(w),int(sum(good[i]['band']=='V' for i in np.flatnonzero(w))*2>sum(w))])
    return np.array(a).T
if __name__=='__main__':
    t,f,e,b=nightly()
    np.savetxt('dd_night.csv',np.c_[t,f,e,b],delimiter=',',header='bjd-2450000,relflux,err,V')
    print(len(t),np.percentile(f,[0,1,5,16,50,84,95,99,100]),np.median(e))
    p=np.arange(100,1500,.1)
    y=BoxLeastSquares(t,np.clip(f,.4,1.1)).power(p,[10,15,20,25,30,35,40])
    for j in range(10):
        i=np.argmax(y.power)
        print('peak',p[i],y.transit_time[i],y.duration[i],y.depth[i],y.power[i])
        if j==0:P,T=p[i],y.transit_time[i]
        y.power[np.abs(p-p[i])<12]=0
    x=(t-T+P/2)%P-P/2
    for k in np.unique(np.rint((t-T)/P)):
        m=np.rint((t-T)/P)==k
        print(k,T+k*P,'missing flux nights',sum(m&(f<.85)), 'near', np.round(np.c_[x,f,e][m&(abs(x)<23)],3).tolist())
    print('outliers',np.c_[t,x,f][(abs(x)>23)&(f<.85)][:20])
    np.savetxt('dd_box.txt',[T,P])
