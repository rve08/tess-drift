from slide_test import *
def process(s,ns=1999):
    tic=ids[s]['tic']
    try:
        r,scores=evaluate(s,ns,plant=True)
        r['status']='pass' if passes(r) else 'screened'
        # leave-one-out per shuffle rank is exchangeable; include observed row
        # and ignore deletion/sign cuts when bounding expected false positives
        count=min(int((ns+1)*.005),sum(scores[1:]>=25))
        r['chance_bound']=float(count/ns if r['nf']>=4 else 0)
        np.save(R/(s+'_scores.npy'),scores)
        print(tic,r['N'],r['nf'],round(r['score'],2),r['p'],r['status'],flush=True)
    except Exception as e:
        print(s,tic,'failed',repr(e),flush=True)
        r=dict(source=s,tic=tic,status='failed',reason=str(e),control=tic in C)
    (R/(s+'.json')).write_text(json.dumps(r,default=lambda v:v.item()),encoding='utf8')
    return r
def table():
    rows=[json.loads((R/(s+'.json')).read_text()) for s in ids if (R/(s+'.json')).exists()]
    if not rows:return
    rows.sort(key=lambda r:r.get('score',-1),reverse=True)
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with open('slide_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    while True:
        todo=[s for s in ids if not (R/(s+'.json')).exists() and ready(s)]
        for s in todo:process(s)
        if todo:table()
        if 'monitor' not in sys.argv or all((R/(s+'.json')).exists() for s in ids) or Path('slide_end').exists():break
        time.sleep(20)
