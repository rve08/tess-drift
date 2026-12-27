"""Run blinded sensitivity trials before the population scan."""
from concurrent.futures import ProcessPoolExecutor
from inventory import base,stars
from fetch import products
from measure import data,measure,DAY,np,starting_star
from detect import ephemeris,detect
import csv

def trial(star):
    star=starting_star(star)
    tic=star['tic']
    curves=data(tic)
    start=min(t[0] for t,y,e in curves.values())
    span=max(t[-1] for t,y,e in curves.values())-start
    phase=.75
    wave_period=.63*span
    def wave(t): return np.sin(2*np.pi*(t-start)/wave_period+phase)
    def analyze(c):
        r,_,_,_=measure(star,c)
        ephem=ephemeris(r,star)
        if not ephem: return {},False
        stats=detect(r,ephem['period'])
        return {v['sector']:v for v in r if v['type']=='p'},stats['flag']
    ref,native=analyze(curves)
    results=[]
    for amp in (20,60,200):
        c={i:(t+amp/DAY*wave(t),y,e) for i,(t,y,e) in curves.items()}
        test,flag=analyze(c)
        both=sorted(test.keys()&ref.keys())
        scale=None
        if len(both)>=7:
            t=np.array([ref[i]['time_btjd'] for i in both])
            delta=np.array([test[i]['oc_seconds']-ref[i]['oc_seconds'] for i in both])
            X=np.column_stack([np.ones(len(t)),(t-start)/span,wave(t)])
            scale=np.linalg.lstsq(X,delta,rcond=None)[0][2]
        matched=scale is not None and abs(scale-amp)<=.25*amp
        results.append([tic,amp,wave_period,len(both),native,flag,scale,bool(matched),
                        bool(matched and flag and not native)])
    return results

if __name__=='__main__':
    items=products()
    chosen=[s for s in stars if sum(o['target_name']==s['tic'] for o in items)>=7]
    with ProcessPoolExecutor(5) as pool, (base/'trials.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('tic amp_s period_d paired native_flag shifted_flag measured_s matched recovered'.split())
        for results in pool.map(trial,chosen):
            out.writerows(results)
            f.flush()
            print(results[0][0],results[0][4],[a[-1] for a in results],flush=True)
