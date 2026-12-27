# V516 Cam: own eclipse times with several baselines, contacts, and the wave outside eclipse
import sys,glob;sys.path.insert(0,'code')
import numpy as np
T_=365936982;P=5.2217860
def load(kind='f'):
    R=[]
    for f in sorted(glob.glob(f'lc4/{T_}_*.npz'),key=lambda x:int(x.split('_')[-1][:-4])):
        d=np.load(f);t,y=d['t'],d[kind].astype(float);g=np.isfinite(t)&np.isfinite(y);R.append((int(d['meta'][0]),t[g],y[g]/np.median(y[g]),float(d['meta'][3])))
    return R
if __name__=='__main__':
    R=load();print([(s,len(t),round(c,3)) for s,t,y,c in R])
    t=np.concatenate([r[1] for r in R]);y=np.concatenate([r[2] for r in R]);T0=None
    # main eclipse epoch from the deepest folded bin
    ph=(t/P)%1;n=1000;i=(ph*n).astype(int);m=np.array([np.median(y[i==k]) if (i==k).sum()>3 else np.nan for k in range(n)]);k=np.nanargmin(m);T0=(k+.5)/n*P;print('T0 mod P',T0,'min %.4f'%m[k])
    x=((t-T0)/P)%1;i=(x*400).astype(int);m=np.array([np.median(y[i==k]) if (i==k).sum()>3 else np.nan for k in range(400)])
    for a in range(0,400,20):print('%.3f '%(a/400),' '.join('%.4f'%v for v in m[a:a+20]))
