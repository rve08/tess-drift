import csv,math,collections
from pathlib import Path
import numpy as np
a=list(csv.DictReader(open('tight_power.csv')))
def val(r,key):return float(r.get(key) or 0)
def sel(r):return val(r,'ratio')>val(r,'MA05') and r.get('sigma') and val(r,'leave_min')>0
unique=lambda rows:len(set(r['source_id'] for r in rows))
timed=[r for r in a if r.get('sigma')]
stable=[r for r in timed if val(r,'ratio')>val(r,'MA05')]
best=list({r['source_id']:r for r in sorted(filter(sel,a),key=lambda r:val(r,'swap_p'),reverse=True)}.values())
best.sort(key=lambda r:(-val(r,'candidate'),val(r,'swap_p'),-val(r,'sigma')))
if __name__=='__main__':
 print('rows',collections.Counter(r['verdict'] for r in a),'stars',collections.Counter(min(x['verdict'] for x in a if x['i']==i) for i in set(r['i'] for r in a)))
 for group in [timed,stable,best]:
    print(len(group),unique(group),sum(val(r,'candidate') for r in group),sum(val(r,'sigma')>=4 for r in group),round(sum(val(r,'swap4') for r in group),2),round(sum(val(r,'lt_recovery') for r in group),1))
 for r in best[:8]:print(r['i'],r['tic'],r['kind'],*(round(val(r,k),4) for k in 'pin P ratio MA05 sigma swap_p amp_s lt_stat lt_p window phase_err cv raw medcv'.split()))
 print('lt',[(r['i'],r['lt_stat'],r['lt_p']) for r in timed if abs(val(r,'lt_stat'))>4])
 print('no',[(r['i'],r['tic']) for r in a if r['verdict']=='no usable TESS'][:5])
