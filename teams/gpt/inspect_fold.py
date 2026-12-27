"""Diagnostic only: show phase localization of missing dips and scatter estimates."""
import csv
from inventory import stars,base
from measure import *
for s,d in zip(stars,csv.DictReader((base/'diagnostics.csv').open())):
    if int(d['n_s'])>0 or int(d['n_p'])==0: continue
    curves=data(s['tic'])
    t0=float(s['t0_btjd'])
    p,_=initialize(curves,t0,float(s['period_d']))
    x,y,a,e=fold(curves,t0,p)
    i=np.argmin(np.where(abs(x-.5)<.35,a,np.inf))
    print(s['tic'], 'min',round(x[i],4),'depth',round((1-a[i])*1e6),'ppm, noise',round(e*1e6),
          'scatter',round(mad(y)*1e6), 'phases and depths')
    for j,(t,f,err) in list(curves.items())[::max(1,len(curves)//6)]:
        prof=gaussian_filter1d(f,5)
        phases=((t-t0)/p)%1
        idx=np.argmin(np.where(abs(phases-.5)<.27,prof,np.inf))
        print('%d:%.3f %.4f'%(j,phases[idx],1-prof[idx]),end='  ')
    print()
