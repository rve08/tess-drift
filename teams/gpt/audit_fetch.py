import r5_data as d
import csv,sys
d.root=d.base/'cache'/'audit'
d.root.mkdir(exist_ok=True)
import laps_data as l
d.root=d.base/'cache'/'audit'
l.g.root=d.root
special=[14,15,80,85,100,101,102,103,104,16,83,99]
priority='165310952 158631654 155168028 30745962 445629492 26542657 102929927 280321964 396486931 265613590 13968858 216088118 244685313 55253556 455725244 255921197 202490797 32000625 129269311 377278259'.split()
targets=list(dict.fromkeys(priority+[r['tic'] for f in ['../claude/shared/quad_laps.csv','../claude/chat3/more_laps_test_times.csv','../claude/chat4/qlp_clock/qlp_time_errors.csv'] for r in d.read(f) if 'error_95_percent_s' not in r or int(r['sector']) in special]))
def inventory():
    for i in range(0,len(targets),35):
        d.ids=targets[i:i+35]
        d.root=l.g.root/str(i)
        d.root.mkdir(exist_ok=True)
        yield from l.files()
def load():
    items=dict(inventory())
    prev={p.name:p for p in (d.base/'cache').rglob('hlsp*lc.fits')}
    files={k:prev.get(r['productFilename'],l.g.root/r['productFilename']) for k,r in items.items()}
    return items,files
if __name__=='__main__':
    items,files=load()
    jobs={}
    for s in special:
        ts=[t for t in targets if (t,s,'ffi') in items and (t,s,'qlp') in items]
        print(s,len(ts),ts[:8],flush=True)
        for t in ts[:3]:
            for tag in ['ffi','qlp']:
                k=t,s,tag
                if not files[k].exists():jobs[k]=items[k]
    with d.ThreadPoolExecutor(5) as pool:list(pool.map(l.g.task,jobs.items()))
    print('missing',[k for k in jobs if not files[k].exists()])
