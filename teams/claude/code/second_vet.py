import json,csv,sys,numpy as np
R=[r for r in json.load(open('data/second.json')) if 'res' in r];E={r['tic']:r for r in csv.DictReader(open('data/all_eligible.csv'))}
L=[]
for r in R:
    for i,q in enumerate(r['res']):
        ratio=q['P']/r['Pin'];alias=min(abs(ratio*j/k-1) for k in range(1,9) for j in range(1,5))
        ok=q['score']>9 and q['ndips']>=3 and q['depth']>0 and alias>.002 and q['sde']>1.5*q['up'] and q['frac']>.8
        L.append(dict(tic=r['tic'],Pin=r['Pin'],rank=i,ok=ok,alias=alias,flip=r['flip'],**q))
G=[l for l in L if l['ok']];best={}
for g in sorted(G,key=lambda g:-g['score']*np.sign(g['depth'])):best.setdefault(g['tic'],[]).append(g)
print('stars searched',len(R),'| stars passing the rule',len(best))
# upside-down control of the same rule
print(f"{'TIC':>10} {'Tmag':>5} {'pair P':>8} {'extra P':>9} {'depth%':>7} {'h':>4} {'score':>6} {'dips':>5} {'all+':>5} {'sde/up':>7}  others")
for t,g in sorted(best.items(),key=lambda kv:-kv[1][0]['score']):
    b=g[0];print(f"{t:>10} {float(E[t]['tmag']):5.1f} {b['Pin']:8.4f} {b['P']:9.5f} {100*b['depth']:7.3f} {b['dur']*24:4.1f} {b['score']:6.1f} {b['ndips']:5d} {b['frac']:5.2f} {b['sde']/max(b['up'],1e-9):7.1f}  ",' '.join('%.4f'%x['P'] for x in g[1:]))
json.dump({t:g for t,g in best.items()},open('data/second_leads.json','w'))
