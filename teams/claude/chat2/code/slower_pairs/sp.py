"""slower pairs: sieve, speeds + positions, sliding light centre, fair clock, orbits of other finds"""
import sys,json,os;sys.path.insert(0,'/home/claude/rv/nh')
import t1
D3='/home/claude/rv/sp/';L3=json.load(open(D3+'list3.json'));K3=json.load(open(D3+'ctl3.json'))
t1.M.update({c['gaia_dr4']:c for c in L3+K3})
import t2,t4,t7;from t2 import *
from concurrent.futures import ProcessPoolExecutor
R0=json.load(open('/home/claude/rv/w2/orbits.json'));ST=json.load(open('/home/claude/rv/w2/stars.json'));V=json.load(open('/home/claude/rv/w2/verdict.json'))
FIND=[(s['tic'],R0[s['tic']]) for s in ST if s['tic'] in R0 and s['tic'] not in('92628769','422252417') and (V[s['tic']]['sn'][0]=='AGREES' or V[s['tic']]['a3'][0]=='AGREES' or s['role']=='check')]
KR=KI[2]
def sieve3(s):
    r=t1.sieve(s);return s,r
def pass0(r): return r.get('p',1)<=.02 and r['swing']>=1.*r['rms']
def p1(r): return r.get('p',1)<=.005 and r['swing']>=1.5*r['rms']
def p2(o): return o.get('shift',0)>=25 and o['shift_p']<=.005
def others(a):
    """share of the confirmed finds' orbits that do as well on this star's clock, same sizes and direction"""
    s,o,H,sd=a;P=M[s]['P_in'];t,m=t4.light(s);k=np.isfinite(m);t,m=t[k],m[k]-np.median(m[k]);x=t-t.mean();T=np.ptp(t);f=1/P+np.arange(-1.5,1.5001,.05)/T
    def best(q,size):
        R=np.exp(np.linspace(np.log(.2),np.log(5),81));A=-R*size/86400;A=A[abs(A)<=.25*P];V=shape(t,*q)[1];w=np.ones(len(x))/sd**2
        for _ in range(3):
            c,fb=t4.scan(x,m,w,V,f,A,H);i=int(np.argmin(c));ph=tau*fb[i]*(x-A[i]*V);X=np.c_[(np.ones(len(x)),)+tuple(g_(k_*ph) for k_ in range(1,H+1) for g_ in(np.cos,np.sin))];co=np.linalg.lstsq(X*np.sqrt(w)[:,None],m*np.sqrt(w),rcond=None)[0];r=m-X@co;w=1/sd**2/(1+(r/sd/3)**2)
        return float(np.sum(9*np.log(1+(r/sd/3)**2)))
    size=o['K']*o['P']*86400/tau/299792.458;L0=best((o['p'][0]*1000,*o['p'][1:4]),size);out=[]
    for tic,r in FIND:
        q=(r['p'][0]*1000,*r['p'][1:4]);z=r['K']*q[0]*86400/tau/299792.458;out.append(best(q,np.sign(z)*abs(size)))
    return float(np.mean(np.array(out)<=L0)),len(out)
def clock3(a):
    s,o=a
    try:
        P=M[s]['P_in'];q=(o['p'][0]*1000,*o['p'][1:4]);size=o['K']*o['P']*86400/tau/299792.458;t,m=t4.light(s);w=t4.clock4(t,m,P,q,size,n=1);r=dict(gain=w['gain'],ratio=w['ratio'],edge=w['edge'],H=w['H'],sd=w['sd'],size=size);r.update(t7.fair(t,m,P,q,size,w['H'],w['sd']));r['others'],r['n_others']=others((s,o,w['H'],w['sd']));return s,r
    except Exception as e: return s,dict(fail=repr(e)[:200])
def p3(w): return 'fair' in w and w['gain']>=25 and w['fair']<=.05 and w['own']<=.05 and .2<=w['ratio']<=5 and not w['fedge']
def p3b(w): return w.get('others',1)<=.1
def verdict(x):
    if 't1' not in x or not p1(x['t1']): return ''
    a,b,c=p2(x.get('t2',{})),p3(x.get('t3',{})),p3b(x.get('t3',{}))
    if a and b and c: return 'REAL'
    if (b and c) or (a and x.get('match',1)<=.1): return 'LIKELY'
    return 'LEAD'
def step0(ids,name='sieve3.json'):
    f=D3+name;Z=json.load(open(f)) if os.path.exists(f) else {}
    todo=[s for s in ids if s not in Z and os.path.exists(pa(s,KR))]
    with ProcessPoolExecutor(2) as ex:
        for s,r in ex.map(sieve3,todo): Z[s]=r
    json.dump(Z,open(f,'w'));return Z
def rest(ids,name='res3.json'):
    f=D3+name;R=json.load(open(f)) if os.path.exists(f) else {};todo=[s for s in ids if s not in R and all(os.path.exists(pa(s,k)) for k in KI)]
    import glob
    with ProcessPoolExecutor(2) as ex:
        for s,r in zip(todo,ex.map(t1.first,todo)): R[s]=dict(t1=r)
        bank=[]
        for z in glob.glob(t1.D+'ep/*_1.npz'):
            u=os.path.basename(z)[:-6];z=np.load(z);q=z['chi']-z['chi'].min()
            if np.percentile(q,90)>=30: bank.append((u,q))
        P=[s for s in todo if p1(R[s]['t1'])]
        for s in P: gn=np.load(t1.D+f'ep/{s}_1.npz')['gn'];R[s]['match']=float(np.mean([gn.max()-(gn-q).max()<=R[s]['t1']['cost'] for u,q in bank if u!=s]))
        J=[(s,R[s]['t1'],k) for s in P for k in(None,1)]
        for (s,_,k),o in zip(J,ex.map(second,J)): R[s]['t2' if k is None else 't2x']=o
        for s,w in ex.map(clock3,[(s,R[s]['t2']) for s in P if 'p' in R[s]['t2']]): R[s]['t3']=w
    for s in todo: R[s]['verdict']=verdict(R[s])
    json.dump(R,open(f,'w'));return R
def tell(s,x):
    r=x['t1'];o=x.get('t2',{});w=x.get('t3',{});c=M[s];return '%s %-6s G %.1f P %.3f flags %s | t1 p %.4f swing %.1f rms %.1f match %.2f | '%(s,x['verdict'],c['G'],c['P_in'],','.join(c['flags']),r['p'],r['swing'],r['rms'],x.get('match',9))+(o.get('fail') or 'lap %.0f e %.2f K %.1f shift %.0f %.4f (shuffled %.0f)'%(o['P'],o['e'],o['K'],o['shift'],o['shift_p'],x.get('t2x',{}).get('shift') or 0))+' | '+(w.get('fail') or ('clock gain %.0f ratio %.2f fair %.3f own %.3f others %.2f'%(w['gain'],w['ratio'],w['fair'],w['own'],w['others']) if w else ''))
