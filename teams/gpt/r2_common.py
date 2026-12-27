from r2_fetch import tics,short,out,cache,base,products
from fetch import filename
import csv, json, numpy as np
from collections import defaultdict,Counter
from measure import DAY, data,mad
from concurrent.futures import ProcessPoolExecutor
def load(name):
    with (base/name).open(newline='') as f: return list(csv.DictReader(f))

def save(name,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (base/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys)
        w.writeheader();w.writerows(rows)

def numeric(r):
    return {k:(float(v) if v else None) for k,v in r.items() if k not in ('tic','flag','class','type')}

pilot={r['tic']:r for r in load('../../data/pilot.csv')}
diag={r['tic']:numeric(r) for r in load('diagnostics.csv')}
team={}
for name in ['claude','gpt','grok']:
    team[name]=defaultdict(dict)
    for r in load('../'+name+'/times.csv'):
        team[name][r['tic'],r['type']][int(r['sector'])]=numeric(r)
ev=defaultdict(list)
for r in load('events.csv'):
    ev[r['tic'],int(r['sector']),r['type']].append((int(r['cycle']),float(r['time_btjd']),float(r['err_seconds'])))
obs=defaultdict(dict)
for o in products(): obs[o['target_name']][o['sequence_number']]=o

def residual(x,y,w=None):
    x=np.array(x);y=np.array(y)
    return y-np.polyval(np.polyfit(x,y,1,w=w),x)
def corr(a,b):
    if len(a)<3 or not (np.ptp(a) and np.ptp(b)):return np.nan
    return np.corrcoef(a,b)[0,1]
def rms(y):return np.sqrt(np.mean(np.array(y)**2))
