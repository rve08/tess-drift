from lens_pool import *
from lens_mast import inventory
import json,hashlib
def unpack(items):
    files={}
    for o in items:
        s=o['sequence_number'];name=o['obs_id'];tag=o['provenance_name']
        if not s or s>105:continue
        if tag=='QLP' and name.endswith('_llc'):fn=name+'.fits';kind='qlp'
        elif tag=='SPOC' and name.endswith('-s') and o['t_exptime']==120:fn=name+'_lc.fits';kind='spoc'
        elif tag=='TESS-SPOC' and name.endswith('_tp'):fn=name[:-3]+'_lc.fits';kind='ffi'
        else:continue
        files.setdefault(s,{})[kind]=[fn,o['t_min'],o['t_max']]
    return files
def plan(rows):
    key='inv_'+hashlib.sha256(','.join(r['tic'] for r in rows).encode()).hexdigest()[:14]
    for j in range(3):
        try:
            a=inventory([r['tic'] for r in rows],key)
            break
        except Exception as e:
            print('retry',key,str(e)[:160],flush=True);time.sleep(6)
    else:
        if len(rows)>20:return plan(rows[:len(rows)//2])+plan(rows[len(rows)//2:])
        for r in rows:err(r['tic'],'length MAST','inventory failed')
        return []
    by=collections.defaultdict(list)
    for o in a:by[o['target_name']].append(o)
    out=[]
    for r in rows:
        obs=unpack(by[r['tic']])
        dates=sorted([next(iter(v.values()))[1:] for v in obs.values()])
        if not dates:continue
        n=1+sum(y[0]-x[1]>120 for x,y in zip(dates,dates[1:]))
        span=dates[-1][1]-dates[0][0]
        if n>=3 and span>=1461:
            out.append(dict(r,seasons=n,span=span,nsec=len(obs),obs=json.dumps(obs)))
    return out
def pick(rows):
    groups={g:[r for r in rows if r['group']==g] for g in ['survey','test','control']}
    targets=groups['survey'][:250]
    test=sorted(groups['test'],key=lambda r:(r['tic']!='450662599',-int(r['seasons']),-int(r['nsec']),-float(r['span'])))[:5]
    control=[];pool_=groups['control'].copy()
    for r in targets[::5]:
        if not pool_:break
        best=min(pool_,key=lambda s:abs(np.log(float(s['inner'])/float(r['inner'])))+.4*abs(float(s['gmag'])-float(r['gmag'])))
        control.append(best);pool_.remove(best)
    if len(control)<50:control.extend(pool_[:50-len(control)])
    return targets+test+control
def main():
    out=[];i=0
    while True:
        ready='completed ' in Path('lens_pool.log').read_text(encoding='utf-8-sig',errors='ignore')
        a=list(csv.DictReader(open(L/'matched.csv'))) if (L/'matched.csv').exists() else []
        if len(a)-i<250 and not ready:time.sleep(10);continue
        if i>=len(a):break
        chunks=[a[k:k+250] for k in range(i,min(i+750,len(a)),250) if k+250<=len(a) or ready]
        with ThreadPoolExecutor(3) as pool:
            for rows,x in zip(chunks,pool.map(plan,chunks)):
                out+=x;i+=len(rows)
                print('coverage',i,collections.Counter(r['group'] for r in out),flush=True)
                if out:
                    save(L/'observed.csv',out)
                    if sum(r['group']=='survey' for r in out)>=250:
                        save(L/'part.csv',[r for r in pick(out) if r['group']=='survey']);(L/'part.csv').replace(L/'early.csv')
    chosen=pick(out);save('length_selection.csv',chosen)
    print('chosen',collections.Counter(r['group'] for r in chosen),flush=True)
if __name__=='__main__':main()
