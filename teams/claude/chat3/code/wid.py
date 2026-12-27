import sys,csv,numpy as np,glob
from astropy.io import fits;from scipy.optimize import least_squares
sys.path.insert(0,'.')
t='377278259';P,T0=2.5221279,1765.93534;TT={int(float(x['sector'])):float(x['late_s']) for x in csv.DictReader(open(f'out2/times/{t}.csv'))}
def shape(x,h,d,s0):   # smooth V/U eclipse: depth d, half width h, power
    z=np.clip(1-np.abs(x/h)**s0[0],0,None)**s0[1];return d*z
for col in('SAP_FLUX','PDCSAP_FLUX'):
    EV=[]
    for f in sorted(glob.glob(f'lc/{t}_*.fits'),key=lambda f:int(f.split('_')[-1][:-5])):
        s=int(f.split('_')[-1][:-5]);d=fits.open(f)[1].data;q=(d['QUALITY']==0)&np.isfinite(d[col])&np.isfinite(d['TIME']);T=d['TIME'][q].astype(float);Y=d[col][q].astype(float)
        for n in range(int((T[0]-T0)/P)-1,int((T[-1]-T0)/P)+2):
            c=T0+n*P+TT[s]/86400;k=abs(T-c)<.16
            if k.sum()<.9*.32*720:continue
            x=(T[k]-c)*24;o=abs(x)>1.35
            if (o&(x<0)).sum()<50 or (o&(x>0)).sum()<50:continue
            q2=np.polyfit(x[o],Y[k][o],2);EV.append((s,x,Y[k]/np.polyval(q2,x)))
    # global shape powers from all, then per sector h,d
    def model(p,x):return 1-shape(x-p[2],p[0],p[1],(p[3],p[4]))
    X=np.concatenate([e[1] for e in EV]);Y=np.concatenate([e[2] for e in EV]);g=least_squares(lambda p:model(p,X)-Y,[1.1,.04,0,2,1],bounds=([.5,0,-.3,.6,.4],[2,.2,.3,6,4]),loss='soft_l1',f_scale=.002).x;print(col,'global',np.round(g,4))
    rng=np.random.default_rng(0)
    for s in sorted(set(e[0] for e in EV)):
        E=[e for e in EV if e[0]==s];fit=lambda E:least_squares(lambda p:model([*p,g[3],g[4]],np.concatenate([e[1] for e in E]))-np.concatenate([e[2] for e in E]),g[:3]).x
        b=fit(E);B=np.array([fit([E[i] for i in rng.integers(0,len(E),len(E))]) for _ in range(40)]);print('S%d n %d half width %.4f +- %.4f h depth %.5f +- %.5f'%(s,len(E),b[0],B[:,0].std(),b[1],B[:,1].std()))
