import sys,json,concurrent.futures as cf;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
G=json.load(open('groups.json'));I=sorted({r['source_id'] for k in 'EF' for r in G[k]});B=[I[i:i+350] for i in range(0,len(I),350)];print(len(I),len(B))
def one(b):
    for _ in range(4):
        r=atap(f"SELECT source_id,solution_type,period,correlations FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(b)})",wait=600)
        if isinstance(r,list): return r
    print('FAILED',len(b));return []
O=[]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(one,B): O+=r;print(len(O),flush=True)
json.dump(O,open('corr.json','w'));print('END')
