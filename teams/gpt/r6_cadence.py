"""Rebin same photometry at 600 s to check the suspected QLP season offset."""
from r6_fit import *
from r5_time import sector,light,mad
rows=[]
for s in sorted(set(sec[:nt].astype(int))):
    if s in [27,28,29,30,33,36,37,39,98]:continue
    a,b,cad,_=light((tic,s,'spoc'))
    assert cad==120
    for k in 'ps':
        native=sector(tic,a,b,cad,k)['oc']
        for shift in range(5):
            n=(len(a)-shift)//5
            t0=a[shift:shift+5*n].reshape(-1,5)
            y0=b[shift:shift+5*n].reshape(-1,5)
            ok=np.ptp(t0,axis=1)<4.1*cad/86400
            long=sector(tic,t0.mean(1)[ok],y0.mean(1)[ok],600,k)['oc']
            rows.append(dict(sector=s,type=k,shift=shift,native=native,long=long,difference=long-native))
    if s==1:print('starting',flush=True)
save('r6_cadence.csv',rows)
for k in 'ps':
    vec=np.array([r['difference'] for r in rows if r['type']==k]).reshape(-1,5)
    print(k,'sector medians',np.percentile(np.median(vec,axis=1),[0,16,50,84,100]),'all',np.percentile(vec,[0,16,50,84,100]))
