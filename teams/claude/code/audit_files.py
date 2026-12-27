# does every star's local file hold every sector MAST has?
import csv,os,sys,json,numpy as np;sys.path.insert(0,'claude');import pipeline as p
for name in sys.argv[1:]:
    rows=[int(r['tic']) for r in csv.DictReader(open(f'data/{name}.csv'))];U={}
    for i in range(0,len(rows),25):U.update(p.query(rows[i:i+25]))
    json.dump({k:sorted(v) for k,v in U.items()},open(f'data/{name}_urls.json','w'))
    miss={};have=0
    for t in rows:
        fn=f'{p.OUT}/{t}.npz'
        if not os.path.exists(fn):continue
        have+=1;m={p.sector(u) for u in U[t]}-{int(x) for x in np.unique(np.load(fn)['s'])}
        if m:miss[t]=sorted(m)
    n=[len({p.sector(u) for u in U[t]}) for t in rows]
    print(name,'local',have,'| files at MAST',sum(map(len,U.values())),'| stars with 0 files',sum(x==0 for x in n),'| >=7 sectors',sum(x>=7 for x in n),'| stars with missing sectors',len(miss),miss,flush=True)
