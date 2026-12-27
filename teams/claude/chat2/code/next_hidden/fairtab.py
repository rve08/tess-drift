import json,csv
D='/home/claude/rv/nh/';R=json.load(open(D+'fair.json'));T={**json.load(open(D+'tic.json')),**json.load(open(D+'tic2.json'))};lim=json.load(open(D+'light_limit.json'));B=json.load(open(D+'fair_both.json'))
P='/mnt/user-data/outputs/chat2/data/';A=[]
for f in('next_hidden','next_hidden_2'):
    for r in csv.DictReader(open(P+f+'.csv')):
        s=r['gaia_dr4']
        if s not in R: continue
        x=R[s];t=(T.get(s) or {}).get('tic','');t2=float(r['t2_score'] or 0)>=25 and float(r['t2_chance'] or 1)<=.005
        base='gain' in x and x['gain']>=25 and .2<=x['ratio']<=5 and not x['edge'];ck=base and x.get('fair',1)<=.05 and x.get('own',1)<=.05
        m=float(r.get('t1b_match') or 1);v='REAL' if t2 and ck else 'LIKELY' if ck or(t2 and m<=.1) else 'LEAD'
        old=r['verdict'];tess='' if 'tfair' not in x else 'agrees' if x['tseasons']>=5 and x['tfair']<=.05 and .2<x['tratio']<5 else 'no' if x['tseasons']>=5 else 'too few seasons'
        A.append(dict(file=f,gaia_dr4=s,tic=t,old_verdict=old,new_verdict=v,gain=round(x.get('gain',0),1),chance_before=x.get('old'),chance_fair=x.get('fair'),chance_both_ways=B.get(s,''),chance_own_outliers=x.get('own') and round(x['own'],3),ratio=round(x.get('ratio',0),2),tess_seasons=x.get('tseasons',''),tess_chance_before=r.get('tess_chance',''),tess_chance_fair=x.get('tfair',''),tess_ratio=round(x['tratio'],2) if 'tratio' in x else '',tess=tess,light_share=round(lim['TIC '+t]['share'],3) if 'TIC '+t in lim else '',light_limit=round(lim['TIC '+t]['max10'],3) if 'TIC '+t in lim else ''))
with open(P+'fair_fakes.csv','w',newline='') as f: w=csv.DictWriter(f,list(A[0]));w.writeheader();w.writerows(A)
for a in sorted(A,key=lambda a:({'REAL':0,'LIKELY':1,'LEAD':2}[a['old_verdict']],a['file'])): print('CHANGE' if a['old_verdict']!=a['new_verdict'] else '      ',*[a[k] for k in('file','tic','old_verdict','new_verdict','gain','chance_before','chance_fair','chance_own_outliers','ratio','|' ) if k in a],'| tess',a['tess_seasons'],a['tess_chance_before'],a['tess_chance_fair'],a['tess_ratio'],a['tess'],R[a['gaia_dr4']].get('fail',''),R[a['gaia_dr4']].get('tfail',''))
