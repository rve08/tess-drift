import json,csv,os
D='/home/claude/rv/nh/';J=lambda f:json.load(open(D+f)) if os.path.exists(D+f) else {}
S=J('sieve2.json');S2=J('sieve2c.json');R=J('res_2.json');R.update(J('res_2c.json'));W=J('w2.json');T=J('tic2.json');CT={c['gaia_dr4'] for c in J('ctl2.json')};B={c['gaia_dr4'] for c in J('list2b.json')};M={c['gaia_dr4']:c for f in('list2','ctl2','list2b') for c in J(f+'.json')}
S.update(S2)
p1=lambda r:r.get('p',1)<=.005 and r['swing']>=1.5*r['rms'];p2=lambda o:o.get('shift',0)>=25 and o['shift_p']<=.005
p3=lambda w:'gain' in w and w['gain']>=25 and w['better']<=.05 and .2<=w['ratio']<=5 and not w['edge']
rows=[]
for s,r in S.items():
    c=M[s];d=dict(gaia_dr4=s,tic=(T.get(s) or {}).get('tic',''),group='control' if s in CT else 'flag' if s in B else 'list',verdict='',G=round(c['G'],2),pair_lap_d=round(c['P_in'],6),n_speeds=r.get('n',''),fail=r.get('fail',''))
    if 'p' in r: d.update(t0_chance=round(r['p'],4),t0_swing=round(r['swing'],2),t0_scatter=round(r['rms'],2))
    x=R.get(s)
    if x and 'p' in x['t1']:
        t=x['t1'];d.update(t1_chance=round(t['p'],4),t1_swing=round(t['swing'],2),t1_scatter=round(t['rms'],2))
        if p1(t):
            o=x['t2'];w=x.get('t3',{});d['verdict']='LEAD';a,b=p2(o),p3(w)
            if 'shift' in o: d.update(t1b_match=round(x['match'],3),t2_score=round(o['shift'],1),t2_chance=round(o['shift_p'],4),speeds_lap_d=round(o['P']),speeds_K=round(abs(o['K']),1))
            if 'gain' in w: d.update(clock_gain=round(w['gain'],1),clock_chance=round(w['better'],3),clock_ratio=round(w['ratio'],2))
            if a and b: d['verdict']='REAL'
            elif b or (a and x['match']<=.1): d['verdict']='LIKELY'
    w=W.get(s,{});t=w.get('tess',{})
    if 'better' in t: d.update(tess_seasons=t['seasons'],tess_chance=round(t['better'],3),tess_ratio=round(t['ratio'],2))
    for k,sf in(('main',''),('gaiaonly','_gaia')):
        o=w.get(k,{})
        if 'Z_m3' in o:
            z='Z_' if o['blend_need']<20 else 'T_'
            for n,q in(('lap_d','P'),('stretch','e'),('tilt_deg','tilt'),('third_suns','m3'),('pair_suns','mpair'),('third_light','light3')):
                for i,u in enumerate(('','_lo','_hi')): d[n+sf+u]=round(o[z+q][i],3)
            d.update({'size_misfit'+sf:round(o['tie_cost'],1),'blend_misfit'+sf:round(o['blend_need'],1)})
    rows.append(d)
rows.sort(key=lambda d:({'REAL':0,'LIKELY':1,'LEAD':2,'':3}[d['verdict']],-float(d.get('clock_gain') or 0)))
k=[]
for d in rows: k+=[x for x in d if x not in k]
with open('/mnt/user-data/outputs/chat2/data/next_hidden_2.csv','w',newline='') as f: w=csv.DictWriter(f,k);w.writeheader();w.writerows(rows)
from collections import Counter
print(Counter((d['group'],d['verdict']) for d in rows))
