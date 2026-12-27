"""all TESS sectors of the 36 stars"""
import sys;sys.path.insert(0,'/home/claude/rv/dep')
from tess2 import *
import json,os
D='/home/claude/rv/pl/';T=json.load(open('/home/claude/rv/cbp/tic.json'))
def one(t):
    d=D+f"lc/T{t['ID']}/";os.makedirs(d,exist_ok=True)
    try:
        S=sorted({int(r['sector']) for r in js('https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=%.5f&dec=%.5f'%(t['ra'],t['dec']))['results'] if int(r['sector'])<200});n=0
        for se in S:
            for p,u in names(str(t['ID']),se):
                if grab(u,d+f's{se:04d}_{p}.fits'): n+=1;break
        return t['ID'],n,len(S)
    except Exception as e: return t['ID'],'ERR',repr(e)[:100]
with cf.ThreadPoolExecutor(5) as p:
    for r in p.map(one,T): print(*r,flush=True)
print('END')
