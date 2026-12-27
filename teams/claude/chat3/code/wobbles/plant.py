from search import *
R={r['tic']:r for r in pickle.load(open('search.pkl','rb'))};A,B=sample()
def sinc(P):x=np.pi*27/P;return np.sin(x)/x
def quick(tic,Tk,add,r):
    """tests a-d without new shuffles: thresholds of the star itself"""
    m=merge(Tk,TEAMS,add);S,D=channels(m);z,f,_,_,j=Tab(S[:,0]).run(S[:,1],S[:,2])
    if z<r['thr002']:return False,f,'a'
    o=tests(tic,Tk,z,f,S,D,r['thr02'],add)
    if not o['b']:return False,f,'b'
    if o['c'] is False:return False,f,'c'
    return (o['d'],f,'' if o['d'] else 'd')
def star(a):
    tic,n=a;r=R[tic];rng=np.random.default_rng(int(tic)%2**31);out=[]
    for K in(3.,5.,10.,20.):
        for _ in range(n):
            P=np.exp(rng.uniform(np.log(40),np.log(1500)));ph=rng.uniform(0,2*np.pi);g=K*sinc(P)
            ok,f,why=quick(tic,T[tic],lambda t:g*np.sin(2*np.pi*t/P+ph),r);span=2600.
            out.append((tic,K,P,bool(ok and abs(f-1/P)<1/span),why))
    return out
def shuffled(a):
    """whole procedure on shuffled sectors: same permutation for all teams and both eclipse types"""
    tic,n=a;rng=np.random.default_rng(int(tic)%2**31+5);r=R[tic];hits=[]
    for _ in range(n):
        q=sorted({s for k in TEAMS for s in T[tic][k]['sec']});pm=dict(zip(q,rng.permutation(q)));Tk={}
        for k,d in T[tic].items():
            src={(a_,b_):i for i,(a_,b_) in enumerate(zip(d['typ'],d['sec']))};idx=[src.get((a_,pm[b_]),-1) for a_,b_ in zip(d['typ'],d['sec'])];idx=np.array(idx);g=idx>=0
            Tk[k]=dict(typ=d['typ'][g],sec=d['sec'][g],t=d['t'][g],r=d['r'][idx[g]],e=d['e'][idx[g]])
        ok,f,why=quick(tic,Tk,None,r);hits.append(ok)
    return tic,sum(hits),n
if __name__=='__main__':
    C=[t for t in A if R[t]['p']>.01]
    with ProcessPoolExecutor(2) as ex:
        out=[x for y in ex.map(star,[(t,30) for t in C]) for x in y];sh=list(ex.map(shuffled,[(t,60) for t in A]))
    pickle.dump((out,sh),open('plant.pkl','wb'))
    print('stars used for planting',len(C));K=np.array([o[1] for o in out]);P=np.array([o[2] for o in out]);ok=np.array([o[3] for o in out]);why=np.array([o[4] for o in out])
    for k in(3,5,10,20):
        q=K==k;print('%2d s: found %.0f%%'%(k,100*ok[q].mean()),'| 40-120 d %.0f%%, 120-400 d %.0f%%, 400-1500 d %.0f%%'%tuple(100*ok[q&(P>=a)&(P<b)].mean() for a,b in((40,120),(120,400),(400,1500))),'| lost at',{w:int((why[q]==w).sum()) for w in'abcd'})
    per={}
    for o in out:per.setdefault(o[0],{}).setdefault(o[1],[]).append(o[3])
    best=sorted(per,key=lambda t:-np.mean(per[t][5.]));print('best clocks (share of 5 s waves found):',[(t,round(np.mean(per[t][5.]),2),round(np.mean(per[t][10.]),2)) for t in best[:12]])
    print('shuffled data: %d leads in %d runs = %.2f%% per star, so %.2f expected in %d stars'%(sum(s[1] for s in sh),sum(s[2] for s in sh),100*sum(s[1] for s in sh)/sum(s[2] for s in sh),len(A)*sum(s[1] for s in sh)/sum(s[2] for s in sh),len(A)))
