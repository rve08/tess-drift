"""Run the unmodified pilot. Injection outputs are never inputs to the search."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from concurrent.futures import ProcessPoolExecutor
import csv
from inventory import stars,base,cache
from measure import measure,data,starting_star
from detect import ephemeris,detect

def one(star):
    star=starting_star(star)
    tic=star['tic']
    curves=data(tic)
    with (cache/'clean'/(tic+'.errors')).open(newline='') as f:
        errors=list(csv.reader(f))
    rows=[]; shapes={}; events=[]
    if curves:
        try:
            rows,failed,shapes,events=measure(star,curves)
            errors.extend(failed)
        except ValueError as exc:
            errors.append([tic,'','','fit',str(exc)])
    ephem=ephemeris(rows,star)
    if not ephem and rows and events:
        # A one-sector baseline can still have multiple independently
        # measured events. Fit the shared slope there, then reference the means.
        indiv=[dict(type=k,cycle=n,time_btjd=t,err_seconds=e)
               for _,k,_,n,t,e in events]
        ephem=ephemeris(indiv,star)
        if ephem:
            for r in rows:
                r['oc_seconds']=(r['time_btjd']-ephem[r['type']]-r['cycle']*ephem['period'])*86400
    if not ephem:
        errors.append([tic,'','','ephemeris','insufficient sector timings to constrain shared period'])
        rows=[]
    stats=detect(rows,ephem.get('period'))
    if stats['n_p']<7:
        errors.append([tic,'p','','eligibility',f"only {stats['n_p']} primary sectors, need 7"])
    stats.update(tic=tic,sectors=len(curves),**ephem)
    for k,v in shapes.items():
        stats.update({k+'_'+key:a for key,a in zip(['phase','hwhm','exponent','depth'],v)})
    if stats['flag']:
        model=stats['model']
        if model=='sinusoid': model+=f" {stats['sine_period']:.1f} d"
        stats['note']=f"{model}, min deletion dBIC {stats['min_loo']:.2f}, {stats['n_p']} p, {stats['shared']} shared"
    return rows,errors,stats,events

def save(name,fields,rows):
    with (base/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields.split(),extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)

def run():
    times=[]; errors=[]; diag=[]; events=[]
    with ProcessPoolExecutor(5) as pool:
        for rows,fail,stats,hits in pool.map(one,stars):
            diag.append(stats)
            times.extend(rows)
            errors.extend(fail)
            events.extend(hits)
            print(len(diag),stats['tic'],stats['n_p'],stats['n_s'],flush=True)
    save('times','tic type sector time_btjd cycle oc_seconds err_seconds n_eclipses',times)
    save('flags','tic class delta_bic peak_to_peak_s median_err_s r_ps note',[d for d in diag if d['flag']])
    save('diagnostics','tic sectors n_p n_s shared period p s p_phase p_hwhm p_exponent p_depth s_phase s_hwhm s_exponent s_depth r_ps flag class peak_to_peak_s median_err_s quad quad_min sine sine_min sine_period',diag)
    with (base/'failed.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['tic','type','sector','stage','reason'])
        writer.writerows(errors)
    with (base/'events.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('tic type sector cycle time_btjd err_seconds'.split())
        writer.writerows(events)
if __name__=='__main__': run()
