"""Run unchanged pilot processing functions, with a separate cache and result files."""
import csv, json, time, sys, re, hashlib
from collections import defaultdict,deque
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
from extended_inventory import cache, stars, base, ids
import fetch,scan,measure,prepare
import numpy as np

fetch.cache=scan.cache=measure.cache=cache
fetch.stars=stars
clean=cache/'clean'
done=cache/'timed'
log=cache/'progress.log'

def checkpoint(tic):
    return done/(tic+'.json')

def fingerprint():
    return {f:hashlib.sha256((base/f).read_bytes()).hexdigest() for f in
            ['fetch.py','prepare.py','measure.py','detect.py','scan.py']}

def check_path(o):
    assert o['target_name'] in ids
    path=fetch.filename(o)
    assert re.fullmatch(r'tess\d+-s\d+-\d+-\d+-s_lc\.fits',path.name)
    assert path.resolve().parent==cache.resolve()
    assert not path.is_symlink()
    return path

def cleanup(items):
    for o in items:
        check_path(o).unlink(missing_ok=True)

def time_star(star,items,download_errors):
    tic=star['tic']
    curves={}
    errors=[]
    if not items:
        errors.append([tic,'','','input','no SPOC 120 s single-sector products in MAST inventory'])
    for o,error in zip(items,download_errors,strict=True):
        sector=o['sequence_number']
        if error:
            errors.append([tic,'',sector,'download',error[-1]])
            continue
        try:
            curves[str(sector)]=prepare.read(o)
        except Exception as exc:
            errors.append([tic,'',sector,'input',str(exc)])
    with (clean/(tic+'.errors')).open('w',newline='') as f:
        csv.writer(f).writerows(errors)
    np.savez(clean/(tic+'.npz'),**curves)
    result=scan.one(star)
    assert result[2]['tic']==tic and result[2]['sectors']==len(curves)
    out=checkpoint(tic)
    partial=out.with_suffix('.tmp')
    partial.write_text(json.dumps(result,allow_nan=False,default=lambda v:v.item()))
    partial.replace(out)
    cleanup(items)
    return tic,len(curves),len(errors)

def assemble():
    rows=[]; diag=[]; failed=[]; events=[]
    for s in stars:
        r,f,d,e=json.loads(checkpoint(s['tic']).read_bytes())
        assert s['tic']==d['tic']
        rows.extend(r); diag.append(d); failed.extend(f); events.extend(e)
    scan.save('times_extended','tic type sector time_btjd cycle oc_seconds err_seconds n_eclipses',rows)
    scan.save('flags_extended','tic class delta_bic peak_to_peak_s median_err_s r_ps note',[d for d in diag if d['flag']])
    scan.save('diagnostics_extended','tic sectors n_p n_s shared period p s p_phase p_hwhm p_exponent p_depth s_phase s_hwhm s_exponent s_depth r_ps flag class peak_to_peak_s median_err_s quad quad_min sine sine_min sine_period',diag)
    for name,fields,table in [('failed','tic type sector stage reason',failed),
                              ('events','tic type sector cycle time_btjd err_seconds',events)]:
        with (base/(name+'_extended.csv')).open('w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(fields.split())
            writer.writerows(table)
    print(len(diag),'targets',len(rows),'rows',len(failed),'log entries',flush=True)

def run():
    clean.mkdir(exist_ok=True)
    done.mkdir(exist_ok=True)
    manifest=cache/'pilot_code.json'
    if not manifest.exists(): manifest.write_text(json.dumps(fingerprint(),indent=2))
    assert json.loads(manifest.read_bytes())==fingerprint()
    grouped=defaultdict(list)
    obs=fetch.products()
    assert len(set((o['target_name'],o['sequence_number']) for o in obs))==len(obs)
    for o in obs:
        check_path(o)
        grouped[o['target_name']].append(o)
    pending=deque()
    for s in stars:
        if checkpoint(s['tic']).exists():
            cleanup(grouped[s['tic']])
        else: pending.append(s)
    print(len(pending),'stars pending',len(obs),'products',flush=True)
    with ThreadPoolExecutor(5) as pool,ProcessPoolExecutor(3) as timing,log.open('a') as report:
        downloading=deque()
        running=[]
        def record(job):
            tic,n,err=job.result()
            print(time.strftime('%H:%M:%S'),tic,n,err,file=report,flush=True)
        while pending or downloading:
            while pending and len(downloading)<5:
                s=pending.popleft()
                targets=grouped[s['tic']]
                downloading.append((s,targets,[pool.submit(fetch.download,o) for o in targets]))
            s,targets,jobs=downloading.popleft()
            errors=[j.result() for j in jobs]
            running.append(timing.submit(time_star,s,targets,errors))
            while running and (running[0].done() or len(running)>=5):
                record(running.pop(0))
        for job in running: record(job)
    assert not list(cache.glob('*.fits'))
    assert json.loads(manifest.read_bytes())==fingerprint()
    assemble()

if __name__=='__main__':
    if '--assemble' in sys.argv: assemble()
    else: run()
