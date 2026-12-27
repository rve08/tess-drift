import json,os,sys,time
from concurrent.futures import ThreadPoolExecutor
from dl import q,get
need=json.load(open('/home/claude/work/gm/plan.json'))['need']
t0=time.time();n=0
with ThreadPoolExecutor(4) as ex:
    for i,tic in enumerate(need):
        if os.path.exists(f'lc/{tic}/DONE'):continue
        os.makedirs('lc/'+tic,exist_ok=True)
        try:R=q(tic)
        except Exception as x:print(tic,'FAILED query',repr(x)[:80],flush=True);continue
        bad=[x for x in ex.map(get,[(tic,r) for r in R]) if x];n+=len(R)
        if bad:print(tic,'FAILED files',bad[:2],flush=True)
        else:open(f'lc/{tic}/DONE','w').write(str(len(R)))
        if i%10==0:print(i,'of',len(need),'files',n,'min %.1f'%((time.time()-t0)/60),flush=True)
print('ALL DONE',n)
