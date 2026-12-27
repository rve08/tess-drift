"""planted bends and second waves in pairs that fit Gaia's clock"""
from run import *
def go(a):
    k,L,w2=a;W2[k]=w2;rng=np.random.default_rng(int(k[1:])%2**32);t,y,e,ec=arr(L);T=(t-t.min())/365.25;o=[]
    for kind in('bend','wave'):
        for A in(30.,100.,300.):
            if kind=='bend': d=A*((t-t.mean())/(5*365.25))**2*(1 if rng.random()<.5 else -1)      # A seconds at five years from the middle: ten years in all
            else: lp=np.exp(rng.uniform(np.log(400),np.log(9000)));d=A*np.sin(tau*t/lp+rng.uniform(0,tau))
            z=stories([(t[j],y[j]+d[j],e[j],ec[j],L[j][4]) for j in range(len(t))],k);g=z['bic'][0]-min(z['bic'][1:]);o.append((kind,A,g>10 and z['best']>1,z['best'],None if kind=='bend' else lp,z['lap2']))
    return k,o
if __name__=='__main__':
    R=json.load(open(D+'r8.json'));K=[k for k,r in R.items() if 'fail' not in r and r['seas']>=4 and r['es']<=.25 and r['bic'][0]-min(r['bic'][1:])<=10][:40]
    with ProcessPoolExecutor(2) as ex: Q=dict(ex.map(go,[(k,R[k]['L'],R[k]['w2']) for k in K]))
    json.dump(Q,open(D+'plants.json','w'));print(len(K))
    for kind in('bend','wave'):
        for A in(30.,100.,300.): v=[x for q in Q.values() for x in q if x[0]==kind and x[1]==A];print(kind,A,'found %d of %d'%(sum(x[2] for x in v),len(v)),'lap within 20%%: %d'%sum(x[2] and x[3]==3 and abs(np.log(x[5]/x[4]))<.18 for x in v) if kind=='wave' else '')
