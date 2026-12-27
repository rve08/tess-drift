import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import leads_timing as lt
import short_data as sd
for tic,P in [('249892331',3.01618564),('143603179',2.877686)]:
    secs=sd.load(tic,'QLP',repair=True)
    print('\n===',tic,'P',P,'secs',[(z['sector'],len(z['t'])) for z in secs])
    shifts={}
    for it in range(3):
        template=lt.build_template(secs,P,shifts)
        for z in secs:
            r=lt.fit_shift(z,P,template,broad=0.08,ngrid=241)
            shifts[z['sector']]=r['delta']
            print('it',it,'sec',z['sector'],'delta',r['delta'],'err',r['err'],'amp',r['amp'],'rms',r['rms'])
    # template min maxima (flux template: min)
    g,v=template
    i=np.argmin(v); c1=g[i]
    m=np.abs(((g-c1-.5+.5)%1)-.5)<.08
    c2=g[np.where(m)[0][np.argmin(v[m])]]
    print('template minima phases',c1,v[i],c2,v[np.where(m)[0][np.argmin(v[m])]])
    for z in secs:
        r=lt.fit_shift(z,P,template,broad=0.08,ngrid=241)
        d=r['delta']; nrep=int(round(np.median(z['t']/P-d)))
        print('  final sec',z['sector'],'delta',d,'err',r['err'],'tprim',(nrep+c1+d)*P,'nrep',nrep)
