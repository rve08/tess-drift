import json,numpy as np
from acvs import load
D='/home/claude/rv/dep/';T=json.load(open(D+'third.json'));E={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/eb_all.json'))};S={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/src_all.json'))};f=lambda v:float(v) if v not in('',None,'null') else np.nan
R=[]
for s in T['lo']+T['cu']:
    P=1/f(E[s]['frequency']);L=[p for k,t,p in T['N'][s] if 'EclipsingBinary' not in t and p==p and p is not None and p>4*P and p>8];o=min(L) if L else np.nan
    if 7.5<f(S[s]['gmag'])<11.8 and f(E[s]['d1'])>=.08 and f(E[s]['d2'])>=.02 and L: R.append(dict(key='G'+s,gaia=s,ra=f(S[s]['ra']),dec=f(S[s]['dec']),P=P,G=f(S[s]['gmag']),d1=f(E[s]['d1']),d2=f(E[s]['d2']),bp_rp=f(S[s]['bp_rp']),lap3=o,tip=o*o/P/365.25,part='A',types=sorted({t for k,t,p in T['N'][s] if 'EclipsingBinary' not in t})))
R.sort(key=lambda r:r['tip']);A=R[:300];print('A',len(A),'tip time up to %.0f yr'%A[-1]['tip'])
no=[r for r in json.load(open(D+'acvs_no.json')) if r['type'] in('ED','ESD','ESD/ED','ED/ESD')];B=[dict(key='A'+r['id'],asas=r['id'],ra=r['ra'],dec=r['dec'],P=r['P'],V=r['V'],amp=r['amp'],t0=r['t0'],type=r['type'],name=r['name'],part='B') for r in no]
third=set(T['lo'])|set(T['cu']);NN=[]
for k in('tb4','tb4s','mo4','ac4','ac4s','nl4','vf4'):
    for x in json.load(open(D+f'nss_{k}.json')):
        p=x.get('period')
        if 'EclipsingBinary' not in x['solution_type']: NN.append(x['source_id'])
NN=set(NN);rng=np.random.default_rng(3);C=[s for s in json.load(open(D+'ids0.json')) if s not in NN and 7.5<f(S[s]['gmag'])<11.8 and f(E[s]['d1'])>=.08 and f(E[s]['d2'])>=.02];C=[C[i] for i in rng.permutation(len(C))[:40]]
K=[dict(key='G'+s,gaia=s,ra=f(S[s]['ra']),dec=f(S[s]['dec']),P=1/f(E[s]['frequency']),G=f(S[s]['gmag']),d1=f(E[s]['d1']),d2=f(E[s]['d2']),bp_rp=f(S[s]['bp_rp']),part='K') for s in C]
json.dump(A+B+K,open(D+'stars.json','w'));print(len(A),len(B),len(K))
