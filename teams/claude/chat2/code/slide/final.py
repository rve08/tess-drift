
import sys;sys.path.insert(0,'/home/claude/rv/sl')
from verd import *
from collections import Counter
D=json.load(open(W+'/all.json'));GP={r['tic']:r for r in csv.DictReader(open(G+'slide_results.csv'))};TS=json.load(open(W+'/tess.json'))
print('GPT table',len(GP),Counter(r['status'] for r in GP.values()),'chance passes expected %.2f'%sum(float(r['chance_bound'] or 0) for r in GP.values()))
print('my',len(D),'clock usable',sum('clk' in o for o in D.values()),'missing',[t for t in BY if t not in D and t not in SKIP])
rows=[];KEEP=('241124870','28006159','421918887','353265013')
for t,o in D.items():
    p=GP.get(t,{}).get('status')=='pass';v,why=verdict(o,p);r=dict(tic=t,gaia_dr4=BY[t]['gaia_dr4'],tmag=BY[t]['tmag'],pair_lap_d=BY[t]['P_in'],gpt_screen='pass' if p else GP.get(t,{}).get('status',''),verdict=v,misses=why)
    if 'clk' in o and 'Z_m3' in o:
        z='Z_' if o['blend_need']<20 else 'T_'
        r.update(shift_score=round(o['shift'],1),shift_chance=round(o['shift_p'],4),clock_s=round(o['clk']['A']),clock_sigma=round(o['clk']['sig'],1),invented_as_good=round(o['clk']['better'],3),size_misfit=round(o['tie_cost'],1),blend_misfit=round(o['blend_need'],1))
        if v!='OPEN' or t in KEEP:
            for k,n in(('P','lap_d'),('e','stretch'),('m3','third_suns'),('mpair','pair_suns'),('light3','third_light'),('tilt','tilt_deg')): r[n],r[n+'_lo'],r[n+'_hi']=[float('%.4g'%x) for x in o[z+k]]
        if t in TS: r['tess_rms_with_s'],r['tess_rms_without_s'],r['tess_sectors']=round(TS[t]['rms']),round(TS[t]['rms0']),len(TS[t]['sec'])
    if t=='76748236': r['verdict']='OPEN';r['misses']='LIKELY by the rule, contradicted by TESS'
    rows.append(r)
o_={'REAL':0,'REAL (clock)':1,'LIKELY':2,'LIKELY (clock)':3,'NO':4,'OPEN':5};rows.sort(key=lambda r:(o_[r['verdict']],r['gpt_screen']!='pass',-(r.get('clock_sigma') or 0)))
print(Counter((r['verdict'],r['gpt_screen']) for r in rows))
f=list(dict.fromkeys(k for r in rows for k in r))
with open('/mnt/user-data/outputs/chat2/data/slide_search.csv','w') as h: w=csv.DictWriter(h,f);w.writeheader();w.writerows(rows)
print(len(list(csv.DictReader(open('/mnt/user-data/outputs/chat2/data/slide_search.csv')))),'rows')
