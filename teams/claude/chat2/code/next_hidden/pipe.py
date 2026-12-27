"""tests 1, 1b, 2 and 3 for list 2: call run(ids, tag)"""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
import t2,t4;from t2 import *
import glob
from concurrent.futures import ProcessPoolExecutor
def p1(r): return r.get('p',1)<=.005 and r['swing']>=1.5*r['rms']
def p2(o): return o.get('shift',0)>=25 and o['shift_p']<=.005
def p3(w): return 'gain' in w and w['gain']>=25 and w['better']<=.05 and .2<=w['ratio']<=5 and not w['edge']
def run(ids,tag,others=()):
    f=D+f'res_{tag}.json';R=json.load(open(f)) if os.path.exists(f) else {}
    todo=[s for s in ids if s not in R and all(os.path.exists(pa(s,k)) for k in KI)]
    with ProcessPoolExecutor(2) as ex:
        for s,r in zip(todo,ex.map(first,todo)): R[s]=dict(t1=r)
        bank=[]
        for z in glob.glob(D+'ep/*_1.npz'):
            s=os.path.basename(z)[:-6];z=np.load(z);q=z['chi']-z['chi'].min()
            if np.percentile(q,90)>=30: bank.append((s,q))
        P=[s for s in todo if p1(R[s]['t1'])]
        for s in P:
            gn=np.load(D+f'ep/{s}_1.npz')['gn'];R[s]['match']=float(np.mean([gn.max()-(gn-q).max()<=R[s]['t1']['cost'] for u,q in bank if u!=s]))
        J=[(s,R[s]['t1'],k) for s in P for k in(None,1,2)]
        for (s,_,k),o in zip(J,ex.map(second,J)):
            if k is None: R[s]['t2']=o
            else: R[s].setdefault('t2x',[]).append([o.get('shift'),o.get('shift_p')])
        J=[(s,M[s]['P_in'],(R[s]['t2']['p'][0]*1000,*R[s]['t2']['p'][1:4]),R[s]['t2']['K']*R[s]['t2']['P']*86400/tau/299792.458) for s in P if 'p' in R[s]['t2']]
        for s,w in ex.map(t4.gog,J): R[s]['t3']=w
        with open(f,'w') as h: json.dump(R,h)
    for s in todo:
        r=R[s]['t1']
        if not p1(r): continue
        o=R[s]['t2'];w=R[s].get('t3',{});print(s,'%s%s%s'%('1','2' if p2(o) else '-','3' if p3(w) else '-'),'G %.1f P %.3f'%(M[s]['G'],M[s]['P_in']),'match %.2f'%R[s]['match'],o.get('fail') or 'lap %.0f e %.2f K %.1f shift %.0f %.4f'%tuple(o[k] for k in('P','e','K','shift','shift_p')),w.get('fail') or ('clock gain %.0f %.3f ratio %.2f'%(w['gain'],w['better'],w['ratio']) if w else ''),R[s]['t2x'][0][0] and round(R[s]['t2x'][0][0]),flush=True)
    print(tag,'done',len(R),'pass 1:',sum(p1(x['t1']) for x in R.values()),flush=True)
    return R
