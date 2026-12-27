"""leave-one-out, shuffled leftovers, swapped clocks, planted signals"""
from run import *
def gainb(r): return r['bic'][0]-min(r['bic'][1:])
def leave(k,r):
    L=r['L'];j=r['best'];o=[]
    for tag in sorted({l[4] for l in L if l[4][0]=='T'})+[x for x in {l[4][0] for l in L} if x!='T']:
        q=[l for l in L if (l[4]!=tag if tag[0]=='T' else l[4][0]!=tag)]
        if len(q)<10: continue
        z=stories(q,k);o.append((tag,z['bic'][0]-min(z['bic'][1:]),z['best']))
    return o
def fake(k,r,n=300,seed=1):
    L=r['L'];t,y,e,ec=arr(L);ec=ec.astype(int);Z=solve(t,y,e,ec,k,'1');mod=y-Z['r'];rng=np.random.default_rng(seed);tel=np.array([l[4][0] for l in L]);tag=np.array([l[4] for l in L]);w=Z['r']/e;c=0;mx=[]
    for _ in range(n):
        v=np.empty(len(t))
        for T in set(tel):
            i=np.where(tel==T)[0]
            if T=='T':
                u=list(dict.fromkeys(tag[i]));p=rng.permutation(len(u))
                for a,b in enumerate(p):
                    ia,ib=np.where(tag==u[a])[0],np.where(tag==u[b])[0];v[ia]=w[ib][np.arange(len(ia))%len(ib)]
            else: v[i]=w[rng.permutation(i)]
        g=stories([(t[j],mod[j]+v[j]*e[j],e[j],ec[j],L[j][4]) for j in range(len(t))],k);d=g['bic'][0]-min(g['bic'][1:]);mx.append(d);c+=(d>10 and g['best']>1 and d>=gainb(r))
    return float(np.mean(np.array(mx)>10)),(1+c)/(n+1)
def go(a):
    k,r=a
    W2[k]=r['w2']
    try: return k,dict(leave=leave(k,r),fake=fake(k,r,int(os.environ.get('NF',100))) if r['seas']>=4 and r['es']<=.25 else None)
    except Exception as x: return k,dict(fail=repr(x)[:200])
if __name__=='__main__':
    R=json.load(open(D+sys.argv[1]));K=[k for k,r in R.items() if 'fail' not in r and r['best']>1 and gainb(r)>10];print(len(K),'with a leftover',flush=True);Q={}
    with ProcessPoolExecutor(2) as ex:
        for k,q in ex.map(go,[(k,R[k]) for k in sorted(K,key=lambda k:-(R[k]['seas']>=4 and R[k]['es']<=.25)*1e6-gainb(R[k]))]): Q[k]=q;json.dump(Q,open(D+sys.argv[2],'w'))
