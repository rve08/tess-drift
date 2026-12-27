from lens_stats import *
from lens_rescue import job
def finalize():
    # Run after the provisional download and all coverage batches have finished.
    allrows=list(csv.DictReader(open(L/'observed.csv')))
    rows=chosen(allrows)
    assert collections.Counter(r['group'] for r in rows)==dict(survey=250,control=50,test=5)
    save('length_final.csv',rows)
    todo=[item for r in rows for item in options(r) if not source(item).exists()]
    print('supplement',len(todo),flush=True)
    with ThreadPoolExecutor(5) as pool:list(pool.map(lambda v:retrieve(v,1),todo))
    Path('length_ready.flag').write_text('download complete\n')
    for i in range(150):
        miss=[r for r in rows if not (fitsdir/(r['tic']+'.csv')).exists()]
        if not miss:break
        time.sleep(3)
    if miss:
        with ProcessPoolExecutor(4) as exe:list(exe.map(work,miss))
    need=[r for r in rows if r['group']!='survey' and not reduce(r,fitsdir/(r['tic']+'.csv'))[0]['usable']]
    with ProcessPoolExecutor(4) as exe:list(exe.map(job,need))
    results=report(rows)
    assert len(results)==305 and len(set(a['tic'] for a in results))==305
    out=[]
    for a in results:
        f=(L/'rescue' if a['clock']=='TESS' else fitsdir)/(a['tic']+'.csv')
        with open(f) as h:out.extend(dict(tic=a['tic'],group=a['group'],**r) for r in csv.DictReader(h))
    save('length_sectors.csv',out)
    print('complete',len(out),flush=True)
if __name__=='__main__':finalize()
