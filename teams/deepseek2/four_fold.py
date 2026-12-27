import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import four_data as fd
PAIRS={'470026602':(1.772187,1.4225802),'306768262':(2.611144,1.7289645),'11479549':(2.75347,2.8234774),'195335089':(1.134705,0.678956)}
for tic,(PA,PB) in PAIRS.items():
    z=fd.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z])
    print('\n=========== TIC',tic,'n',len(T),'t',round(T.min()),round(T.max()),'rms',round(np.std(Y),4))
    for lab,P0 in [('A',PA),('B',PB)]:
        # refine period PDM around P0 +-0.5% with 100 bins
        def stat(P):
            idx=np.minimum(((T/P)%1*100).astype(int),99); cnt=np.bincount(idx,minlength=100); mean=np.bincount(idx,Y,100)/np.maximum(cnt,1); return np.sum((Y-mean[idx])**2)
        Ps=np.linspace(P0*0.995,P0*1.005,1001); vals=np.array([stat(P) for P in Ps]); P=Ps[np.argmin(vals)]
        print(' ',lab,'P0',P0,'Pdm',P,'stat',vals.min())
        ph=(T/P)%1; nb=100; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
        # top local minima
        mins=[k for k in range(nb) if np.isfinite(prof[k]) and prof[k]<0.98 and prof[k]<=prof[(k-1)%nb] and prof[k]<=prof[(k+1)%nb]]
        mins=sorted(mins,key=lambda k:prof[k])[:8]
        print('   minima:',[(round((k+.5)/nb,3),round(prof[k],3)) for k in mins])
        # print profile every 5 bins
        print('   ',' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,5)))
