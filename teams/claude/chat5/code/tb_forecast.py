# Forecast that can be checked later: main and second eclipses of the three pairs, once a season from 2026 to 2032, with the spread of the final chains
import sys;sys.path.insert(0,'code')
from tb_final import *
from datetime import datetime,timedelta
out=[]
for t,f in((260502102,'out/all_260502102_a.pkl'),(141685465,'out/all_141685465_pro.pkl'),(373915220,'out/all_373915220_a.pkl')):
    d,P,L,I,ne=get(f,n=24,seed=9);S=setup(t,PR[t],'both',TBP);S.jit=4.;TT=[]
    for p,inn in zip(P,I):
        S.inner=list(inn);z=S.solve(p,inn,4);S.inner=z[0];A=[];b=[]
        for j,k in enumerate('ps'):r=z[2][k][3];w=1/np.hypot(S.obs[k][2],S.jit);A.append(np.c_[np.full(len(r),j==0),np.full(len(r),j==1),(S.obs[k][3]-2600)/1000]*w[:,None]);b.append(r*w)
        ty,tm,inc,dm=S.model(S.expand(p),2500.,6600.);T={}
        for k,c in(('p',0),('s',1)):x=tm[ty==c];T0,P_=S.ck[k];N=np.round((x-T0)/P_).astype(int);T[k]=dict(zip(N,x))
        TT.append(T)
    for y in range(2026,2033):
        for k in 'ps':
            T0,P_=S.ck[k];t0=(datetime(y,7,1)-datetime(2014,12,8,12)).days;N=int(np.ceil((t0-T0)/P_));v=np.array([T[k].get(N,np.nan) for T in TT]);v=v[np.isfinite(v)]
            if len(v)>10:m=np.median(v);out.append((t,'main' if k=='p' else 'second',N,'%.5f'%(m+2457000),(datetime(2014,12,8,12)+timedelta(days=m)).strftime('%Y-%m-%d %H:%M'),round(v.std()*86400),round((m-T0-N*P_)*1440,2)))
import csv
with open('out/tilted_orbits_forecast.csv','w',newline='') as h:
    w=csv.writer(h);w.writerow(['tic','eclipse','cycle','predicted_BJD_TDB','date_UTC_about','error_s','minutes_late_against_steady_clock']);w.writerows(out)
for o in out:print(*o)
